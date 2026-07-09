#!/bin/bash
# CharityChain - Start All Services
# Usage: bash start.sh

set -e
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}"
echo "╔══════════════════════════════════════════════╗"
echo "║       CharityChain - Startup Script          ║"
echo "║  Flask + MySQL + Hardhat + MetaMask + AI     ║"
echo "╚══════════════════════════════════════════════╝"
echo -e "${NC}"

ROOT=$(cd "$(dirname "$0")" && pwd)
BLOCKCHAIN="$ROOT/blockchain"
BACKEND="$ROOT/backend"

# ── 1. Check Node.js ──────────────────────────────────────────────────────────
echo -e "${YELLOW}[1/6] Checking Node.js...${NC}"
if ! command -v node &>/dev/null; then
  echo -e "${RED}Node.js not found! Install from https://nodejs.org${NC}"; exit 1
fi
echo "  Node: $(node -v)"

# ── 2. Check Python ───────────────────────────────────────────────────────────
echo -e "${YELLOW}[2/6] Checking Python...${NC}"
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}Python 3 not found!${NC}"; exit 1
fi
echo "  Python: $(python3 --version)"

# ── 3. Install Blockchain deps ────────────────────────────────────────────────
echo -e "${YELLOW}[3/6] Installing Hardhat dependencies...${NC}"
cd "$BLOCKCHAIN"
if [ ! -d "node_modules" ]; then
  npm install --silent
fi
echo "  Hardhat ready"

# ── 4. Install Python deps ────────────────────────────────────────────────────
echo -e "${YELLOW}[4/6] Installing Python dependencies...${NC}"
cd "$BACKEND"
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "  Created .env from .env.example"
fi
pip3 install -r requirements.txt -q
echo "  Python packages ready"

# ── 5. Start Hardhat Node ─────────────────────────────────────────────────────
echo -e "${YELLOW}[5/6] Starting Hardhat node (port 8545)...${NC}"
cd "$BLOCKCHAIN"
npx hardhat node > "$ROOT/logs/hardhat.log" 2>&1 &
HARDHAT_PID=$!
echo "  Hardhat PID: $HARDHAT_PID"
sleep 4

# Deploy contract
echo "  Deploying CharityChain smart contract..."
npx hardhat run scripts/deploy.js --network localhost >> "$ROOT/logs/hardhat.log" 2>&1
echo "  Contract deployed!"

# ── 6. Seed Database ──────────────────────────────────────────────────────────
echo -e "${YELLOW}[6/6] Seeding MySQL database with 100 NGOs...${NC}"
cd "$BACKEND"
python3 seed_db.py
echo "  Database seeded!"

# ── 7. Start Flask Backend ────────────────────────────────────────────────────
echo -e "${GREEN}Starting Flask backend (port 5000)...${NC}"
mkdir -p "$ROOT/logs"
python3 app.py > "$ROOT/logs/flask.log" 2>&1 &
FLASK_PID=$!
echo "  Flask PID: $FLASK_PID"
sleep 2

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  CharityChain is RUNNING!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  Frontend:    Open frontend/index.html in browser"
echo "               (Use VS Code Live Server or http-server)"
echo "  Backend API: http://127.0.0.1:5000/api"
echo "  Blockchain:  http://127.0.0.1:8545 (Hardhat)"
echo "  Admin Login: admin / admin123"
echo "  Test Users:  rahul/rahul123  priya/priya123"
echo -e "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Save PIDs
echo "HARDHAT_PID=$HARDHAT_PID" > "$ROOT/logs/pids.txt"
echo "FLASK_PID=$FLASK_PID" >> "$ROOT/logs/pids.txt"
