"""
CharityChain AI Module
- Fraud Detection using GradientBoostingClassifier
- NGO Impact Summary Generator
- Chatbot Assistant
"""

import numpy as np
import re
import json
import random
from datetime import datetime

# ── Fraud Detection ──────────────────────────────────────────────────────────
try:
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available. Using rule-based fraud detection.")


KNOWN_BLACKLIST_PATTERNS = [
    "fraud", "fake", "scam", "test", "dummy", "bogus",
    "xyz", "abc123", "temp", "demo", "null"
]

VALID_STATE_PREFIXES = [
    "MH", "DL", "KA", "TN", "UP", "GJ", "RJ", "WB", "MP",
    "AP", "TS", "KL", "OR", "OD", "JH", "BR", "PB", "HR",
    "HP", "UK", "AS", "NL", "MN", "TR", "MZ", "AR", "SK",
    "GA", "CH", "DD", "DN", "JK", "LA", "PY", "AN", "LD"
]


class FraudDetector:
    """
    ML-powered NGO fraud detection.
    Uses GradientBoostingClassifier trained on synthetic NGO data.
    Falls back to rule-based if sklearn unavailable.
    """

    def __init__(self):
        self.model = None
        self.scaler = None
        self._train()

    def _extract_features(self, ngo: dict) -> list:
        """Extract numerical features from NGO dict."""
        name = (ngo.get("name") or "").lower()
        reg = (ngo.get("reg_number") or ngo.get("regNumber") or "").upper()
        mission = (ngo.get("mission") or "")
        email = (ngo.get("email") or "").lower()
        category = (ngo.get("category") or "")
        donor_count = int(ngo.get("donor_count") or ngo.get("donorCount") or 0)
        total_received = float(ngo.get("total_received") or ngo.get("totalReceived") or 0)
        proofs_count = len(ngo.get("proofs") or [])

        # Feature 1: Name suspicious keywords
        name_suspicious = int(any(p in name for p in KNOWN_BLACKLIST_PATTERNS))

        # Feature 2: Valid state prefix in reg number
        reg_valid = 0
        if reg:
            parts = reg.split("/")
            if parts and parts[0] in VALID_STATE_PREFIXES:
                reg_valid = 1

        # Feature 3: Reg number has proper format (STATE/YEAR/NUMBER)
        reg_format_ok = int(bool(re.match(r"^[A-Z]{2}/\d{4}/\d{5,6}$", reg)))

        # Feature 4: Mission length (longer = more legitimate usually)
        mission_length = min(len(mission) / 200.0, 1.0)  # normalize to 0-1

        # Feature 5: Mission clarity (has specific action words)
        action_words = ["provide", "support", "empower", "train", "educate",
                       "rehabilitat", "distribut", "build", "fund", "promote"]
        mission_clarity = min(sum(w in mission.lower() for w in action_words) / 3.0, 1.0)

        # Feature 6: Has valid email domain
        email_valid = int("@" in email and "." in email.split("@")[-1]
                         and not any(p in email for p in ["test", "fake", "temp"]))

        # Feature 7: Has category
        has_category = int(bool(category))

        # Feature 8: Donor count normalized
        donor_score = min(donor_count / 100.0, 1.0)

        # Feature 9: Has impact proofs (activity evidence)
        proof_score = min(proofs_count / 5.0, 1.0)

        # Feature 10: Funding amount reasonable
        funding_ok = int(0 < total_received < 50000000)

        return [
            name_suspicious, reg_valid, reg_format_ok, mission_length,
            mission_clarity, email_valid, has_category, donor_score,
            proof_score, funding_ok
        ]

    def _train(self):
        """Train on synthetic NGO data."""
        if not SKLEARN_AVAILABLE:
            return

        # Generate synthetic training data (legitimate NGOs)
        legit = []
        for _ in range(300):
            legit.append([
                0,  # no suspicious name
                1,  # valid state prefix
                1,  # valid reg format
                random.uniform(0.4, 1.0),  # good mission length
                random.uniform(0.3, 1.0),  # good clarity
                1,  # valid email
                1,  # has category
                random.uniform(0.1, 1.0),  # donors
                random.uniform(0.2, 1.0),  # proofs
                1,  # funding ok
            ])

        # Fraudulent NGOs
        fraud = []
        for _ in range(100):
            fraud.append([
                random.choice([0, 1]),
                random.choice([0, 0, 1]),  # often no valid prefix
                0,  # bad reg format
                random.uniform(0.0, 0.2),  # short mission
                random.uniform(0.0, 0.15),
                random.choice([0, 1]),
                random.choice([0, 1]),
                random.uniform(0.0, 0.05),
                random.uniform(0.0, 0.1),
                random.choice([0, 1]),
            ])

        X = np.array(legit + fraud)
        y = np.array([0] * len(legit) + [1] * len(fraud))  # 0=legit, 1=fraud

        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)

        self.model = GradientBoostingClassifier(
            n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42
        )
        self.model.fit(X_scaled, y)

    def analyze(self, ngo: dict) -> dict:
        """
        Returns fraud analysis result dict.
        {
          "fraud_score": int 0-100 (higher = safer),
          "fraud_status": "verified"|"warning"|"flagged",
          "is_fraud": bool,
          "confidence": float,
          "checks": {check_name: bool, ...},
          "reason": str
        }
        """
        features = self._extract_features(ngo)
        checks = {
            "name_ok": not features[0],
            "reg_state_valid": bool(features[1]),
            "reg_format_valid": bool(features[2]),
            "mission_detailed": features[3] > 0.3,
            "mission_clear": features[4] > 0.2,
            "email_valid": bool(features[5]),
            "category_set": bool(features[6]),
            "has_donors": features[7] > 0,
            "has_proofs": features[8] > 0,
            "funding_reasonable": bool(features[9]),
        }

        if SKLEARN_AVAILABLE and self.model:
            X = np.array([features])
            X_scaled = self.scaler.transform(X)
            proba = self.model.predict_proba(X_scaled)[0]
            fraud_prob = proba[1]  # probability of fraud
            is_fraud = fraud_prob > 0.45

            # Convert to 0-100 safety score (higher = safer)
            score = int((1 - fraud_prob) * 100)
        else:
            # Rule-based fallback
            passed = sum(checks.values())
            total = len(checks)
            score = int((passed / total) * 100)
            is_fraud = score < 50
            fraud_prob = 1 - (score / 100)

        # Clamp and categorize
        score = max(5, min(99, score))
        if is_fraud:
            status = "flagged"
        elif score < 70:
            status = "warning"
        else:
            status = "verified"

        failed_checks = [k for k, v in checks.items() if not v]
        reason = (
            f"Passed {sum(checks.values())}/{len(checks)} checks. "
            + (f"Issues: {', '.join(failed_checks)}" if failed_checks else "All checks passed.")
        )

        return {
            "fraud_score": score,
            "fraud_status": status,
            "is_fraud": is_fraud,
            "confidence": round(float(1 - fraud_prob), 3),
            "checks": checks,
            "reason": reason,
            "analyzed_at": datetime.utcnow().isoformat()
        }


# ── Chatbot ──────────────────────────────────────────────────────────────────
CHATBOT_RESPONSES = {
    "greeting": [
        "Hello! 👋 I'm the CharityChain Assistant. I can help you with donations, NGO information, blockchain transactions, and more! What would you like to know?",
        "Hi there! 😊 Welcome to CharityChain. How can I assist you today? You can ask me about donating, NGOs, your transaction history, or how blockchain ensures transparency.",
    ],
    "donation": [
        "💚 To donate, go to your User Dashboard → Donate tab. Choose an NGO, enter the amount in INR or ETH, and confirm via MetaMask. Every donation is recorded on the Hardhat blockchain for full transparency.",
        "Donating on CharityChain is simple! 1) Login to your account 2) Click 'Donate' in the sidebar 3) Select your NGO 4) Enter amount 5) Confirm via MetaMask. Your transaction gets a unique hash on the blockchain!",
    ],
    "blockchain": [
        "🔗 CharityChain uses the Ethereum-compatible Hardhat blockchain (Chain ID 31337). All donations, fund usage, and NGO impact proofs are stored immutably on-chain. MetaMask connects your wallet securely.",
        "Our blockchain is powered by Solidity smart contracts on Hardhat. Key benefits: ✅ Immutable records ✅ No middlemen ✅ Real-time verification ✅ Every rupee traceable",
    ],
    "ngo": [
        "🏛 CharityChain hosts 100 verified NGOs across categories: Healthcare, Education, Environment, Women Empowerment, Child Welfare, Disaster Relief, Animal Welfare, Elder Care and more. All are AI fraud-checked!",
        "Our NGOs are verified using AI fraud detection (GradientBoostingClassifier). Each NGO must submit proof of fund utilization before withdrawing donations. Full transparency guaranteed!",
    ],
    "metamask": [
        "🦊 MetaMask is a crypto wallet browser extension. For CharityChain: 1) Install MetaMask from metamask.io 2) Add Hardhat network (RPC: http://127.0.0.1:8545, Chain ID: 31337) 3) Connect when prompted",
        "To set up MetaMask for CharityChain: Install → Create Wallet → Add Network (localhost:8545, chainId 31337) → Connect. Your donations will be signed securely without sharing your private keys!",
    ],
    "fraud": [
        "🤖 Our AI fraud detection uses a GradientBoostingClassifier model that analyzes 10 parameters: NGO name, registration format, mission clarity, email validity, donor activity, proof submissions, and more.",
        "Fraud scores are 0-100 (higher = safer). ✅ 70+ = Verified ⚠️ 50-69 = Under Review 🚨 Below 50 = Flagged. Admin can suspend fraudulent NGOs instantly from the dashboard.",
    ],
    "transaction": [
        "📊 All transactions are visible in the Public Feed on the homepage. Every transaction includes: donor name, NGO name, amount, purpose, and blockchain hash for verification.",
        "Transaction transparency is core to CharityChain. You can track any donation from donor → NGO wallet → impact proof. Nothing is hidden!",
    ],
    "register": [
        "📝 To register: Click 'Get Started' → Choose 'User' or 'NGO' → Fill your details → Connect MetaMask for wallet address → Submit. NGOs will get AI fraud analysis instantly!",
        "Registration is free! Users can start donating immediately. NGOs must provide: Name, Registration Number, Category, Mission statement, and wallet address. Fraud analysis runs automatically.",
    ],
    "admin": [
        "🔐 Admin can login with credentials on the Admin Login page. Admin features: Manage NGOs/Users, Allocate government grants, Run fraud analysis, View all transactions, Monitor blockchain nodes.",
    ],
    "impact": [
        "🌟 NGOs post Impact Proofs showing how funds were used. Each proof includes title, description, amount used, category, and optional images. All proofs are stored on the blockchain!",
        "Impact Proofs are how NGOs maintain donor trust. Example: 'Distributed 500 wheelchairs in Pune - ₹1,45,000'. Donors can see exactly how their money was spent.",
    ],
    "default": [
        "I'm not sure about that, but I'm happy to help! Ask me about: 💚 Donations | 🏛 NGOs | 🔗 Blockchain | 🦊 MetaMask | 🤖 Fraud Detection | 📊 Transactions | 📝 Registration",
        "Great question! I can help with donations, NGO information, blockchain transparency, MetaMask setup, fraud detection, and platform navigation. What would you like to know more about?",
    ]
}


class Chatbot:
    """Rule-based chatbot for CharityChain platform queries."""

    KEYWORD_MAP = {
        "greeting": ["hello", "hi", "hey", "namaste", "good morning", "good evening", "howdy", "greet"],
        "donation": ["donat", "give", "fund", "contribute", "support", "pay", "send money", "₹", "inr", "rupee"],
        "blockchain": ["blockchain", "chain", "block", "ethereum", "eth", "contract", "smart", "hardhat", "decentrali"],
        "ngo": ["ngo", "organisation", "organization", "charity", "nonprofit", "non-profit", "ngo list", "which ngo"],
        "metamask": ["metamask", "wallet", "connect wallet", "web3", "account", "private key"],
        "fraud": ["fraud", "scam", "fake", "detect", "ai check", "fraud score", "verify", "legit", "trust"],
        "transaction": ["transaction", "tx", "history", "record", "ledger", "transfer", "hash", "receipt"],
        "register": ["register", "signup", "sign up", "create account", "join", "enroll"],
        "admin": ["admin", "administrator", "manage", "control", "dashboard"],
        "impact": ["impact", "proof", "evidence", "utiliz", "spent", "used fund", "report"],
    }

    def respond(self, message: str, context: dict = None) -> str:
        msg = message.lower().strip()

        # Detect intent
        for intent, keywords in self.KEYWORD_MAP.items():
            if any(kw in msg for kw in keywords):
                responses = CHATBOT_RESPONSES.get(intent, CHATBOT_RESPONSES["default"])
                return random.choice(responses)

        # Context-aware response
        if context:
            if context.get("role") == "ngo":
                return ("As an NGO, you can submit Impact Proofs, view your fund balance, "
                        "manage projects, and update your profile. What do you need help with?")
            elif context.get("role") == "user":
                return ("As a donor, you can browse NGOs, make donations via MetaMask, "
                        "track your donation history, and view NGO impact reports. What would you like to do?")

        return random.choice(CHATBOT_RESPONSES["default"])


# ── Singleton instances ──────────────────────────────────────────────────────
_fraud_detector = None
_chatbot = None


def get_fraud_detector() -> FraudDetector:
    global _fraud_detector
    if _fraud_detector is None:
        _fraud_detector = FraudDetector()
    return _fraud_detector


def get_chatbot() -> Chatbot:
    global _chatbot
    if _chatbot is None:
        _chatbot = Chatbot()
    return _chatbot


def analyze_ngo_fraud(ngo: dict) -> dict:
    return get_fraud_detector().analyze(ngo)


def chatbot_respond(message: str, context: dict = None) -> str:
    return get_chatbot().respond(message, context)


def generate_impact_summary(ngo: dict) -> str:
    """Generate an AI-written impact summary for an NGO."""
    name = ngo.get("name", "This NGO")
    category = ngo.get("category", "General")
    total_received = float(ngo.get("total_received") or ngo.get("totalReceived") or 0)
    donor_count = int(ngo.get("donor_count") or ngo.get("donorCount") or 0)
    proofs = ngo.get("proofs") or []

    summary_parts = [f"{name} works in the {category} sector."]

    if total_received > 0:
        summary_parts.append(
            f"To date, they have received ₹{total_received:,.0f} from {donor_count} generous donors."
        )

    if proofs:
        summary_parts.append(
            f"They have submitted {len(proofs)} impact proof(s) demonstrating transparent fund utilization."
        )

    used = sum(p.get("amount", 0) for p in proofs)
    if used > 0:
        pct = min(int((used / total_received) * 100), 100) if total_received > 0 else 0
        summary_parts.append(f"{pct}% of received funds have been accounted for via proofs.")

    summary_parts.append(
        "All transactions are recorded immutably on the CharityChain blockchain for full transparency."
    )

    return " ".join(summary_parts)
