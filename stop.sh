#!/bin/bash
# CharityChain - Stop All Services
ROOT=$(cd "$(dirname "$0")" && pwd)
PIDS="$ROOT/logs/pids.txt"

if [ -f "$PIDS" ]; then
  source "$PIDS"
  [ -n "$HARDHAT_PID" ] && kill "$HARDHAT_PID" 2>/dev/null && echo "Stopped Hardhat ($HARDHAT_PID)"
  [ -n "$FLASK_PID" ]   && kill "$FLASK_PID"   2>/dev/null && echo "Stopped Flask ($FLASK_PID)"
  rm -f "$PIDS"
fi

# Also kill by port
fuser -k 8545/tcp 2>/dev/null; echo "Port 8545 cleared"
fuser -k 5000/tcp 2>/dev/null; echo "Port 5000 cleared"
echo "All services stopped."
