#!/bin/bash

echo "======================================"
echo " Starting SDN Network"
echo "======================================"

cd ~/sdn-project/topology

if [ ! -f run-nat.py ]; then
    echo "ERROR: run-nat.py not found!"
    exit 1
fi

echo
echo "[1] Cleaning previous network..."
sudo mn -c >/dev/null 2>&1

echo
echo "[2] Starting Mininet topology..."
echo

sudo python3 run-nat.py
