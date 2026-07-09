<<<<<<< HEAD
# CharityChain - Industry-Level Blockchain Charity Platform

> **Final Year Project** | Flask + MySQL + Hardhat + MetaMask + AI Fraud Detection + Chatbot

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (Browser)                    │
│              frontend/index.html                         │
│   HTML/CSS/JS • MetaMask • Chatbot Widget               │
└───────────────────┬─────────────────────────────────────┘
                    │ REST API (http://127.0.0.1:5000/api)
                    │ JWT Auth
┌───────────────────▼─────────────────────────────────────┐
│                 FLASK BACKEND (Python)                   │
│  backend/app.py • Flask + JWT + bcrypt + web3           │
│  Routes: /auth /ngos /transactions /proofs /ai /admin   │
└───────────┬──────────────────────────┬──────────────────┘
            │                          │
   ┌────────▼────────┐      ┌──────────▼──────────┐
   │  MySQL Database  │      │  Hardhat Blockchain  │
   │  charitychain    │      │  localhost:8545      │
   │  - users         │      │  chainId: 31337      │
   │  - ngos (100)    │      │  CharityChain.sol    │
   │  - transactions  │      │  Smart Contract      │
   │  - impact_proofs │      └──────────────────────┘
   │  - projects      │
   │  - fraud_reports │      ┌──────────────────────┐
   │  - chatbot_logs  │      │   AI Module (Python) │
   └──────────────────┘      │  GradientBoosting    │
                             │  Fraud Detection     │
                             │  Chatbot Engine      │
                             └──────────────────────┘
```

---

## ✅ Features

| Feature | Technology | Status |
|---|---|---|
| User/NGO/Admin Auth | Flask-JWT, bcrypt | ✅ |
| 100 NGOs in MySQL | pymysql, seeder | ✅ |
| Blockchain Donations | Hardhat + Solidity | ✅ |
| MetaMask Integration | Web3.js | ✅ |
| AI Fraud Detection | GradientBoostingClassifier | ✅ |
| AI Chatbot | Rule-based + Backend API | ✅ |
| Impact Proofs on Chain | Solidity events | ✅ |
| Fund Allocation (Admin) | Flask + Web3 | ✅ |
| Transaction History | MySQL + Public Feed | ✅ |
| Fraud Reporting | On-chain + DB | ✅ |
| Admin Dashboard | Full CRUD | ✅ |

---

## ⚡ Quick Start

### Prerequisites
- **Node.js** v18+ — https://nodejs.org
- **Python** 3.9+ — https://python.org
- **MySQL** 8.0+ — https://mysql.com
- **MetaMask** browser extension — https://metamask.io

---

### Step 1 — MySQL Setup

```bash
# Start MySQL and run schema
mysql -u root -p < backend/schema.sql
```

Or manually in MySQL shell:
```sql
CREATE DATABASE charitychain;
```

---

### Step 2 — Environment Config

```bash
cp backend/.env.example backend/.env
# Edit backend/.env if your MySQL password is different from 'root'
```

---

### Step 3 — Install Dependencies

```bash
# Blockchain deps
cd blockchain
npm install

# Python deps
cd ../backend
pip install -r requirements.txt
```

---

### Step 4 — Start Hardhat Node

Open Terminal 1:
```bash
cd blockchain
npx hardhat node
```

You should see 20 test accounts with 10,000 ETH each.

---

### Step 5 — Deploy Smart Contract

Open Terminal 2:
```bash
cd blockchain
npx hardhat run scripts/deploy.js --network localhost
```

Output:
```
✅ CharityChain deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
📄 Deployment info saved to backend/contract_deployment.json
```

---

### Step 6 — Seed Database (100 NGOs)

```bash
cd backend
python seed_db.py
```

Output:
```
✅ 3 sample users seeded
✅ 100 NGOs seeded
✅ 65 transactions seeded
✅ 52 impact proofs seeded
```

---

### Step 7 — Start Flask Backend

Open Terminal 3:
```bash
cd backend
python app.py
```

Backend starts at http://127.0.0.1:5000

Test it: http://127.0.0.1:5000/api/health

---

### Step 8 — Open Frontend

Open `frontend/index.html` using:
- **VS Code**: Right-click → Open with Live Server (port 5500)
- **Or**: `npx http-server frontend -p 5500`

---

### Step 9 — MetaMask Setup

1. Install MetaMask from metamask.io
2. Open MetaMask → Networks → Add Network:
   - **Network Name**: Hardhat Local
   - **RPC URL**: http://127.0.0.1:8545
   - **Chain ID**: 31337
   - **Currency**: ETH
3. Import a Hardhat test account:
   - Copy a private key from the Hardhat node output
   - MetaMask → Import Account → Paste private key

---

## 🔑 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| User | rahul | rahul123 |
| User | priya | priya123 |
| User | amit | amit123 |
| NGO | aarogya | aarogya123 |
| NGO | greenearth | green123 |
| NGO | smilefoundation | smile123 |

---

## 📡 API Reference

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Register user/NGO |
| POST | /api/auth/login | Login |
| GET | /api/auth/me | Get current user |

### NGOs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/ngos | List all NGOs |
| GET | /api/ngos/:username | Get NGO details |

### Transactions
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/transactions | Public transaction feed |
| POST | /api/transactions/donate | Record donation |
| GET | /api/transactions/my | My transactions |

### AI
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/ai/chatbot | Chat with AI assistant |
| POST | /api/ai/fraud-check | Run fraud analysis |
| GET | /api/ai/impact-summary/:username | Get impact summary |

### Admin (JWT required)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/admin/overview | Dashboard stats |
| GET | /api/admin/ngos | All NGOs |
| PUT | /api/admin/ngos/:username/status | Update NGO status |
| POST | /api/admin/allocate | Allocate funds |

---

## 🔗 Smart Contract Functions

```solidity
// NGO Management
registerNGO(address, name, regNumber, category, mission)
updateNGOStatus(address, NGOStatus)
updateFraudScore(address, score)

// Donations
donate(payable ngoAddr, purpose)         // payable
allocateFunds(payable ngoAddr, details)  // admin only

// Impact
submitImpactProof(title, description, amountUsed, category, ipfsHash)

// Reporting
reportFraud(ngoAddr, reason)

// Views
getNGO(address), getAllNGOs(), getPlatformStats()
getDonation(id), getNGODonations(addr)
getImpactProof(id), getNGOProofs(addr)
```

---

## 🤖 AI Module

### Fraud Detection (10 features)
1. Suspicious name keywords
2. Valid Indian state prefix in registration number
3. Registration format (STATE/YEAR/NUMBER)
4. Mission statement length
5. Mission clarity (action words)
6. Email validity
7. Category set
8. Donor count
9. Impact proof submissions
10. Funding amount reasonableness

**Score**: 0-100 (70+ = Verified, 50-69 = Warning, <50 = Flagged)

### Chatbot
- Rule-based intent detection (10 intents)
- Context-aware (role-based responses)
- Backend API with DB logging
- Local fallback when backend offline

---

## 📁 Project Structure

```
charitychain/
├── frontend/
│   └── index.html              # Complete UI (unchanged)
├── backend/
│   ├── app.py                  # Flask API (40+ endpoints)
│   ├── schema.sql              # MySQL schema (8 tables)
│   ├── seed_db.py              # Seeds 100 NGOs + data
│   ├── requirements.txt        # Python deps
│   ├── .env.example            # Environment template
│   └── contract_deployment.json # Auto-generated after deploy
├── blockchain/
│   ├── contracts/
│   │   └── CharityChain.sol    # Main smart contract
│   ├── scripts/
│   │   └── deploy.js           # Deployment script
│   ├── hardhat.config.js       # Hardhat config
│   └── package.json
├── ai_module/
│   └── ai_engine.py            # FraudDetector + Chatbot
├── logs/                       # Runtime logs
├── start.sh                    # Start all services
└── stop.sh                     # Stop all services
```

---

## 🎓 Technologies Used

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, JavaScript (Vanilla), MetaMask Web3 |
| Backend | Python 3, Flask, Flask-JWT-Extended, Flask-CORS |
| Database | MySQL 8, pymysql |
| Blockchain | Solidity 0.8.20, Hardhat, ethers.js |
| AI/ML | scikit-learn (GradientBoostingClassifier), numpy |
| Security | bcrypt, JWT tokens, CORS |
| Integration | web3.py, MetaMask (window.ethereum) |

---

*Built as a final year Computer Science capstone project.*
=======
# CharityTracking-System
CharityChain is a blockchain-based charity donation platform that uses Flask, MySQL, Ethereum smart contracts, MetaMask, and AI fraud detection to ensure secure, transparent, and tamper-proof donation tracking. It enables donors to make verified donations, NGOs to manage campaigns, and administrators to monitor transactions in real time.
>>>>>>> 6c5ed9061f8824ca0ee0970212d16dec506ad156
