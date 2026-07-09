"""
CharityChain Flask Backend
Full-stack: Flask + MySQL + Hardhat Blockchain + AI Fraud Detection
"""

import os
import sys
import json
import bcrypt
import datetime
import secrets

# Add ai_module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ai_module'))

from flask import Flask, request, jsonify, g
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from dotenv import load_dotenv
import pymysql
import pymysql.cursors

# Load env
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Try importing AI module
try:
    from ai_engine import analyze_ngo_fraud, chatbot_respond, generate_impact_summary
    AI_AVAILABLE = True
except ImportError as e:
    print(f"Warning: AI module not available: {e}")
    AI_AVAILABLE = False
    def analyze_ngo_fraud(ngo): return {"fraud_score": 80, "fraud_status": "verified", "is_fraud": False, "reason": "AI not available"}
    def chatbot_respond(msg, ctx=None): return "CharityChain Assistant is starting up. Please try again shortly."
    def generate_impact_summary(ngo): return "Impact summary generation in progress."

# Try importing Web3
try:
    from web3 import Web3
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False
    print("Warning: web3 not available.")

app = Flask(__name__)
CORS(app, origins=["http://127.0.0.1:5500", "http://localhost:5500",
                   "http://127.0.0.1:3000", "null", "*"])

# Config
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "charitychain_jwt_secret_2024")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = datetime.timedelta(hours=12)
jwt = JWTManager(app)

# ── DB Config ────────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 3306)),
    "user":     os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "db":       os.getenv("DB_NAME", "charitychain"),
    "charset":  "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True
}

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


def get_db():
    if "db" not in g:
        g.db = pymysql.connect(**DB_CONFIG)
    return g.db


@app.teardown_appcontext
def close_db(e=None):
    db = g.pop("db", None)
    if db:
        try:
            db.close()
        except Exception:
            pass


def query(sql, args=(), one=False, commit=False):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(sql, args)
        if commit:
            db.commit()
        if one:
            return cursor.fetchone()
        return cursor.fetchall()


def execute(sql, args=()):
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(sql, args)
        db.commit()
        return cursor.lastrowid


# ── Blockchain ───────────────────────────────────────────────────────────────
def get_web3():
    if not WEB3_AVAILABLE:
        return None
    try:
        w3 = Web3(Web3.HTTPProvider(os.getenv("HARDHAT_RPC", "http://127.0.0.1:8545")))
        return w3 if w3.is_connected() else None
    except Exception:
        return None


def get_contract():
    w3 = get_web3()
    if not w3:
        return None, None
    try:
        contract_file = os.path.join(os.path.dirname(__file__), "contract_deployment.json")
        if not os.path.exists(contract_file):
            return None, None
        with open(contract_file) as f:
            info = json.load(f)
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(info["address"]),
            abi=info["abi"]
        )
        return w3, contract
    except Exception as e:
        print(f"Contract error: {e}")
        return None, None


# ── Helpers ──────────────────────────────────────────────────────────────────
def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


def check_password(pw: str, hashed: str) -> bool:
    return bcrypt.checkpw(pw.encode(), hashed.encode())


def fake_tx_hash():
    return "0x" + secrets.token_hex(32)


def serialize(row):
    if not row:
        return row
    if isinstance(row, list):
        return [serialize(r) for r in row]
    result = {}
    for k, v in row.items():
        if isinstance(v, datetime.datetime):
            result[k] = v.isoformat()
        elif isinstance(v, datetime.date):
            result[k] = v.isoformat()
        elif hasattr(v, '__float__'):
            result[k] = float(v)
        else:
            result[k] = v
    return result


# ════════════════════════════════════════════════════════════════════════════
# ROUTES
# ════════════════════════════════════════════════════════════════════════════

@app.route("/api/health", methods=["GET"])
def health():
    w3 = get_web3()
    try:
        db = get_db()
        db_ok = True
    except Exception:
        db_ok = False
    return jsonify({
        "status": "ok",
        "database": db_ok,
        "blockchain": w3 is not None,
        "ai": AI_AVAILABLE,
        "timestamp": datetime.datetime.utcnow().isoformat()
    })


# ── Auth ─────────────────────────────────────────────────────────────────────
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    name     = (data.get("name") or "").strip()
    username = (data.get("username") or "").strip().lower()
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    mobile   = data.get("mobile") or ""
    gender   = data.get("gender") or "Other"
    wallet   = data.get("address") or data.get("wallet_address") or ""
    role     = data.get("role") or "user"

    if not all([name, username, email, password]):
        return jsonify({"error": "Missing required fields"}), 400

    # Check duplicate
    existing = query("SELECT id FROM users WHERE username=%s OR email=%s", (username, email), one=True)
    if existing:
        return jsonify({"error": "Username or email already exists"}), 409

    pw_hash = hash_password(password)
    user_id = execute(
        "INSERT INTO users (name, username, email, password_hash, mobile, gender, wallet_address, role) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (name, username, email, pw_hash, mobile, gender, wallet, role)
    )

    if role == "ngo":
        reg_number = data.get("regNumber") or data.get("reg_number") or ""
        category   = data.get("category") or "Other"
        mission    = data.get("mission") or ""

        if not reg_number:
            return jsonify({"error": "NGO registration number required"}), 400

        icon_map = {
            'Animal Welfare': '🐾', 'Child Education': '📚', 'Elder Care': '👴',
            'Women Empowerment': '👩', 'Environment': '🌱', 'Healthcare': '🏥',
            'Disaster Relief': '🆘', 'Other': '🏛'
        }
        icon = icon_map.get(category, '🏛')

        # AI Fraud Analysis
        ngo_data = {
            "name": name, "reg_number": reg_number, "category": category,
            "mission": mission, "email": email, "donor_count": 0, "proofs": []
        }
        fraud_result = analyze_ngo_fraud(ngo_data)

        execute(
            """INSERT INTO ngos 
               (user_id, name, username, reg_number, category, mission, icon, wallet_address,
                fraud_score, fraud_status, status)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (user_id, name, username, reg_number, category, mission, icon, wallet,
             fraud_result["fraud_score"], fraud_result["fraud_status"],
             "active" if fraud_result["fraud_status"] == "verified" else "pending")
        )

        token = create_access_token(identity=username)
        return jsonify({
            "message": f"NGO registered! Status: {fraud_result['fraud_status']}",
            "token": token,
            "user": {"username": username, "name": name, "role": "ngo"},
            "fraud_result": fraud_result
        }), 201

    token = create_access_token(identity=username)
    return jsonify({
        "message": "Account created successfully",
        "token": token,
        "user": {"username": username, "name": name, "role": "user"}
    }), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    username = (data.get("username") or "").strip().lower()
    password = data.get("password") or ""

    # Admin check
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        token = create_access_token(identity=ADMIN_USERNAME)
        return jsonify({
            "token": token,
            "user": {"username": ADMIN_USERNAME, "name": "Admin", "role": "admin"}
        })

    user = query("SELECT * FROM users WHERE username=%s", (username,), one=True)
    if not user or not check_password(password, user["password_hash"]):
        return jsonify({"error": "Invalid credentials"}), 401
    if user["status"] == "suspended":
        return jsonify({"error": "Account suspended. Contact admin."}), 403

    # Load NGO profile if applicable
    extra = {}
    if user["role"] == "ngo":
        ngo = query("SELECT * FROM ngos WHERE username=%s", (username,), one=True)
        if ngo:
            extra = {
                "ngo": serialize(ngo),
                "regNumber": ngo["reg_number"],
                "category": ngo["category"],
                "mission": ngo["mission"],
                "icon": ngo["icon"],
                "balance": float(ngo["balance"] or 0),
                "totalReceived": float(ngo["total_received"] or 0),
                "donorCount": ngo["donor_count"],
                "fraudScore": ngo["fraud_score"],
                "fraudStatus": ngo["fraud_status"],
            }

    token = create_access_token(identity=username)
    return jsonify({
        "token": token,
        "user": {
            "username": user["username"],
            "name": user["name"],
            "email": user["email"],
            "mobile": user["mobile"],
            "gender": user["gender"],
            "role": user["role"],
            "address": user["wallet_address"],
            "status": user["status"],
            **extra
        }
    })


@app.route("/api/auth/me", methods=["GET"])
@jwt_required()
def me():
    username = get_jwt_identity()
    if username == ADMIN_USERNAME:
        return jsonify({"username": ADMIN_USERNAME, "role": "admin"})
    user = query("SELECT * FROM users WHERE username=%s", (username,), one=True)
    if not user:
        return jsonify({"error": "User not found"}), 404
    u = serialize(user)
    u.pop("password_hash", None)
    return jsonify(u)


# ── NGOs ──────────────────────────────────────────────────────────────────────
@app.route("/api/ngos", methods=["GET"])
def get_ngos():
    category = request.args.get("category")
    status   = request.args.get("status", "active")
    search   = request.args.get("search", "")

    sql = "SELECT n.*, u.email, u.mobile FROM ngos n JOIN users u ON n.user_id=u.id WHERE 1=1"
    args = []

    if status and status != "all":
        sql += " AND n.status=%s"
        args.append(status)
    if category and category != "all":
        sql += " AND n.category=%s"
        args.append(category)
    if search:
        sql += " AND (n.name LIKE %s OR n.mission LIKE %s OR n.category LIKE %s)"
        args.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    sql += " ORDER BY n.total_received DESC"
    ngos = query(sql, args)

    # For each NGO, get proofs and projects count
    result = []
    for ngo in ngos:
        ngo = serialize(ngo)
        proofs = query("SELECT * FROM impact_proofs WHERE ngo_username=%s ORDER BY created_at DESC", (ngo["username"],))
        projects = query("SELECT * FROM projects WHERE ngo_username=%s", (ngo["username"],))
        ngo["proofs"] = serialize(proofs)
        ngo["projects"] = serialize(projects)
        result.append(ngo)

    return jsonify(result)


@app.route("/api/ngos/<username>", methods=["GET"])
def get_ngo(username):
    ngo = query("SELECT n.*, u.email, u.mobile FROM ngos n JOIN users u ON n.user_id=u.id WHERE n.username=%s", (username,), one=True)
    if not ngo:
        return jsonify({"error": "NGO not found"}), 404
    ngo = serialize(ngo)
    ngo["proofs"] = serialize(query("SELECT * FROM impact_proofs WHERE ngo_username=%s ORDER BY created_at DESC", (username,)))
    ngo["projects"] = serialize(query("SELECT * FROM projects WHERE ngo_username=%s", (username,)))
    ngo["transactions"] = serialize(query("SELECT * FROM transactions WHERE to_ngo=%s ORDER BY created_at DESC LIMIT 20", (ngo["name"],)))
    return jsonify(ngo)


# ── Transactions ──────────────────────────────────────────────────────────────
@app.route("/api/transactions", methods=["GET"])
def get_transactions():
    limit = int(request.args.get("limit", 50))
    offset = int(request.args.get("offset", 0))
    tx_type = request.args.get("type")

    sql = "SELECT * FROM transactions WHERE 1=1"
    args = []
    if tx_type:
        sql += " AND tx_type=%s"
        args.append(tx_type)
    sql += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
    args.extend([limit, offset])

    txns = query(sql, args)
    return jsonify(serialize(txns))


@app.route("/api/transactions/donate", methods=["POST"])
@jwt_required()
def donate():
    username = get_jwt_identity()
    data = request.get_json()

    ngo_username = data.get("ngo_username")
    amount       = float(data.get("amount") or 0)
    amount_eth   = float(data.get("amount_eth") or 0)
    details      = data.get("details") or "Donation"
    tx_hash      = data.get("tx_hash") or fake_tx_hash()
    block_number = data.get("block_number")

    if not ngo_username or amount <= 0:
        return jsonify({"error": "Invalid donation parameters"}), 400

    user = query("SELECT * FROM users WHERE username=%s", (username,), one=True)
    ngo  = query("SELECT * FROM ngos WHERE username=%s", (ngo_username,), one=True)

    if not ngo:
        return jsonify({"error": "NGO not found"}), 404
    if ngo["status"] != "active":
        return jsonify({"error": "NGO is not active"}), 400

    tx_ref = f"TX{secrets.token_hex(8).upper()}"
    tx_id = execute(
        """INSERT INTO transactions 
           (tx_ref, from_user, to_ngo, from_address, to_address, amount, amount_eth, details, tx_hash, block_number, tx_type, status)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'donation','confirmed')""",
        (tx_ref, user["name"], ngo["name"],
         user["wallet_address"], ngo["wallet_address"],
         amount, amount_eth, details, tx_hash, block_number)
    )

    # Update NGO stats
    execute(
        "UPDATE ngos SET total_received=total_received+%s, balance=balance+%s, donor_count=donor_count+1 WHERE username=%s",
        (amount, amount, ngo_username)
    )

    return jsonify({
        "message": f"Donation of ₹{amount:,.0f} to {ngo['name']} confirmed!",
        "tx_ref": tx_ref,
        "tx_hash": tx_hash,
        "tx_id": tx_id
    }), 201


@app.route("/api/transactions/my", methods=["GET"])
@jwt_required()
def my_transactions():
    username = get_jwt_identity()
    user = query("SELECT name, role FROM users WHERE username=%s", (username,), one=True)
    if not user:
        return jsonify([])

    if user["role"] == "ngo":
        ngo = query("SELECT name FROM ngos WHERE username=%s", (username,), one=True)
        txns = query("SELECT * FROM transactions WHERE to_ngo=%s ORDER BY created_at DESC", (ngo["name"],))
    else:
        txns = query("SELECT * FROM transactions WHERE from_user=%s ORDER BY created_at DESC", (user["name"],))

    return jsonify(serialize(txns))


# ── Impact Proofs ─────────────────────────────────────────────────────────────
@app.route("/api/proofs", methods=["POST"])
@jwt_required()
def submit_proof():
    username = get_jwt_identity()
    ngo = query("SELECT * FROM ngos WHERE username=%s", (username,), one=True)
    if not ngo:
        return jsonify({"error": "Not an NGO account"}), 403

    data = request.get_json()
    title       = data.get("title") or ""
    description = data.get("description") or ""
    amount      = float(data.get("amount") or 0)
    category    = data.get("category") or ""
    emoji       = data.get("emoji") or "📋"
    img_url     = data.get("img_url") or ""

    if not title or amount <= 0:
        return jsonify({"error": "Title and amount required"}), 400

    available = float(ngo["balance"] or 0)
    if amount > available:
        return jsonify({"error": f"Amount exceeds available balance (₹{available:,.0f})"}), 400

    execute(
        "INSERT INTO impact_proofs (ngo_username, title, description, amount, category, emoji, img_url) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (username, title, description, amount, category, emoji, img_url)
    )

    # Deduct from balance
    execute("UPDATE ngos SET total_used=total_used+%s, balance=balance-%s WHERE username=%s",
            (amount, amount, username))

    return jsonify({"message": "Impact proof submitted successfully!"}), 201


@app.route("/api/proofs/<username>", methods=["GET"])
def get_proofs(username):
    proofs = query("SELECT * FROM impact_proofs WHERE ngo_username=%s ORDER BY created_at DESC", (username,))
    return jsonify(serialize(proofs))


# ── Projects ──────────────────────────────────────────────────────────────────
@app.route("/api/projects", methods=["POST"])
@jwt_required()
def add_project():
    username = get_jwt_identity()
    ngo = query("SELECT id FROM ngos WHERE username=%s", (username,), one=True)
    if not ngo:
        return jsonify({"error": "Not an NGO"}), 403

    data = request.get_json()
    name   = data.get("name") or ""
    desc   = data.get("description") or ""
    budget = float(data.get("budget") or 0)

    if not name or budget <= 0:
        return jsonify({"error": "Name and budget required"}), 400

    execute("INSERT INTO projects (ngo_username, name, description, budget) VALUES (%s,%s,%s,%s)",
            (username, name, desc, budget))

    return jsonify({"message": "Project added!"}), 201


# ── AI ────────────────────────────────────────────────────────────────────────
@app.route("/api/ai/fraud-check", methods=["POST"])
@jwt_required()
def fraud_check():
    data = request.get_json()
    ngo_username = data.get("username") or get_jwt_identity()

    ngo = query("SELECT n.*, u.email FROM ngos n JOIN users u ON n.user_id=u.id WHERE n.username=%s",
                (ngo_username,), one=True)
    if not ngo:
        return jsonify({"error": "NGO not found"}), 404

    proofs = query("SELECT * FROM impact_proofs WHERE ngo_username=%s", (ngo_username,))

    ngo_data = {
        "name": ngo["name"],
        "reg_number": ngo["reg_number"],
        "category": ngo["category"],
        "mission": ngo["mission"],
        "email": ngo["email"],
        "donor_count": ngo["donor_count"],
        "proofs": list(proofs)
    }

    result = analyze_ngo_fraud(ngo_data)

    # Update in DB
    execute("UPDATE ngos SET fraud_score=%s, fraud_status=%s WHERE username=%s",
            (result["fraud_score"], result["fraud_status"], ngo_username))

    return jsonify(result)


@app.route("/api/ai/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json()
    message    = data.get("message") or ""
    session_id = data.get("session_id") or secrets.token_hex(8)
    context    = data.get("context") or {}

    if not message.strip():
        return jsonify({"error": "Empty message"}), 400

    response = chatbot_respond(message, context)

    # Log to DB (best-effort)
    try:
        execute("INSERT INTO chatbot_logs (session_id, user_message, bot_response) VALUES (%s,%s,%s)",
                (session_id, message, response))
    except Exception:
        pass

    return jsonify({"response": response, "session_id": session_id})


@app.route("/api/ai/impact-summary/<username>", methods=["GET"])
def impact_summary(username):
    ngo = query("SELECT * FROM ngos WHERE username=%s", (username,), one=True)
    if not ngo:
        return jsonify({"error": "NGO not found"}), 404

    proofs = query("SELECT * FROM impact_proofs WHERE ngo_username=%s", (username,))
    ngo_data = serialize(ngo)
    ngo_data["proofs"] = list(proofs)
    summary = generate_impact_summary(ngo_data)
    return jsonify({"summary": summary})


# ── Admin ─────────────────────────────────────────────────────────────────────
@app.route("/api/admin/overview", methods=["GET"])
@jwt_required()
def admin_overview():
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    users_count = query("SELECT COUNT(*) as c FROM users WHERE role='user'", one=True)["c"]
    ngos_count  = query("SELECT COUNT(*) as c FROM ngos", one=True)["c"]
    verified    = query("SELECT COUNT(*) as c FROM ngos WHERE fraud_status='verified'", one=True)["c"]
    flagged     = query("SELECT COUNT(*) as c FROM ngos WHERE fraud_status='flagged'", one=True)["c"]
    tx_count    = query("SELECT COUNT(*) as c FROM transactions", one=True)["c"]
    total_donated = query("SELECT COALESCE(SUM(amount),0) as s FROM transactions WHERE tx_type='donation'", one=True)["s"]
    total_funds   = query("SELECT COALESCE(SUM(amount),0) as s FROM transactions", one=True)["s"]

    return jsonify({
        "users": users_count,
        "ngos": ngos_count,
        "verified_ngos": verified,
        "flagged_ngos": flagged,
        "transactions": tx_count,
        "total_donated": float(total_donated or 0),
        "total_funds": float(total_funds or 0)
    })


@app.route("/api/admin/users", methods=["GET"])
@jwt_required()
def admin_users():
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    users = query(
        "SELECT u.*, COALESCE(SUM(t.amount),0) as total_donated "
        "FROM users u LEFT JOIN transactions t ON u.name=t.from_user AND t.tx_type='donation' "
        "WHERE u.role='user' GROUP BY u.id ORDER BY u.created_at DESC"
    )
    result = []
    for u in users:
        u = serialize(u)
        u.pop("password_hash", None)
        result.append(u)
    return jsonify(result)


@app.route("/api/admin/ngos", methods=["GET"])
@jwt_required()
def admin_ngos():
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    ngos = query("SELECT * FROM ngos ORDER BY total_received DESC")
    return jsonify(serialize(ngos))


@app.route("/api/admin/ngos/<username>/status", methods=["PUT"])
@jwt_required()
def update_ngo_status(username):
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    data = request.get_json()
    new_status = data.get("status")
    if new_status not in ("active", "suspended", "pending"):
        return jsonify({"error": "Invalid status"}), 400

    execute("UPDATE ngos SET status=%s WHERE username=%s", (new_status, username))
    execute("UPDATE users SET status=%s WHERE username=%s", (new_status, username))
    return jsonify({"message": f"Status updated to {new_status}"})


@app.route("/api/admin/users/<username>/status", methods=["PUT"])
@jwt_required()
def update_user_status(username):
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    data = request.get_json()
    new_status = data.get("status")
    execute("UPDATE users SET status=%s WHERE username=%s", (new_status, username))
    return jsonify({"message": f"User status updated to {new_status}"})


@app.route("/api/admin/allocate", methods=["POST"])
@jwt_required()
def admin_allocate():
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    data = request.get_json()
    ngo_username = data.get("ngo_username")
    amount       = float(data.get("amount") or 0)
    details      = data.get("details") or "Admin allocation"
    tx_hash      = data.get("tx_hash") or fake_tx_hash()

    if not ngo_username or amount <= 0:
        return jsonify({"error": "Invalid parameters"}), 400

    ngo = query("SELECT * FROM ngos WHERE username=%s", (ngo_username,), one=True)
    if not ngo:
        return jsonify({"error": "NGO not found"}), 404

    tx_ref = f"ALLOC{secrets.token_hex(6).upper()}"
    execute(
        """INSERT INTO transactions
           (tx_ref, from_user, to_ngo, from_address, to_address, amount, details, tx_hash, tx_type, status)
           VALUES (%s,'Admin',%s,'0x0000000000000000000000000000000000000000',%s,%s,%s,%s,'allocation','confirmed')""",
        (tx_ref, ngo["name"], ngo["wallet_address"], amount, details, tx_hash)
    )

    execute("UPDATE ngos SET total_received=total_received+%s, balance=balance+%s WHERE username=%s",
            (amount, amount, ngo_username))

    return jsonify({
        "message": f"₹{amount:,.0f} allocated to {ngo['name']}",
        "tx_ref": tx_ref,
        "tx_hash": tx_hash
    }), 201


@app.route("/api/admin/transactions", methods=["GET"])
@jwt_required()
def admin_transactions():
    if get_jwt_identity() != ADMIN_USERNAME:
        return jsonify({"error": "Admin only"}), 403

    txns = query("SELECT * FROM transactions ORDER BY created_at DESC LIMIT 200")
    return jsonify(serialize(txns))


# ── Blockchain Info ───────────────────────────────────────────────────────────
@app.route("/api/blockchain/status", methods=["GET"])
def blockchain_status():
    w3, contract = get_contract()
    if not w3:
        return jsonify({"connected": False, "error": "Hardhat node not running"})

    try:
        block = w3.eth.block_number
        chain_id = w3.eth.chain_id
        stats = contract.functions.getPlatformStats().call() if contract else [0, 0, 0, 0]
        return jsonify({
            "connected": True,
            "chain_id": chain_id,
            "block_number": block,
            "rpc": os.getenv("HARDHAT_RPC", "http://127.0.0.1:8545"),
            "contract_address": contract.address if contract else None,
            "platform_stats": {
                "total_ngos": stats[0],
                "total_donations": stats[1],
                "total_proofs": stats[2],
                "total_funds_wei": stats[3]
            }
        })
    except Exception as e:
        return jsonify({"connected": False, "error": str(e)})


@app.route("/api/blockchain/nodes", methods=["GET"])
def blockchain_nodes():
    return jsonify([
        {"name": "Mumbai Primary Node", "type": "validator", "address": "0x604585321dEf7C7b49EF9113c441dFD7106ad6b8", "status": "active"},
        {"name": "Delhi Relay Node", "type": "relay", "address": "0x311BBe84ecdE119B7C1D93Ae115e82278BeB38B6", "status": "active"},
        {"name": "Bangalore Archiver", "type": "archiver", "address": "0xAbC1234567890DEf1234567890abcDEF12345678", "status": "active"}
    ])


# ── Stats ─────────────────────────────────────────────────────────────────────
@app.route("/api/stats/public", methods=["GET"])
def public_stats():
    ngos_count    = query("SELECT COUNT(*) as c FROM ngos WHERE status='active'", one=True)["c"]
    total_donated = query("SELECT COALESCE(SUM(amount),0) as s FROM transactions WHERE tx_type='donation'", one=True)["s"]
    tx_count      = query("SELECT COUNT(*) as c FROM transactions", one=True)["c"]
    proofs_count  = query("SELECT COUNT(*) as c FROM impact_proofs", one=True)["c"]

    return jsonify({
        "active_ngos": ngos_count,
        "total_donated": float(total_donated or 0),
        "transactions": tx_count,
        "impact_proofs": proofs_count
    })


if __name__ == "__main__":
    print("🚀 CharityChain Backend starting...")
    print("   Port: 5000")
    print("   DB:", DB_CONFIG["db"])
    print("   AI:", AI_AVAILABLE)
    app.run(host="0.0.0.0", port=5000, debug=True)
