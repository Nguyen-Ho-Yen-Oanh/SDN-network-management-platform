#!/bin/bash

echo "======================================"
echo " Starting OSKen Controller"
echo "======================================"

cd ~/sdn-project/controller

if [ ! -f simple_switch.py ]; then
    echo "ERROR: simple_switch.py not found!"
    exit 1
fi

echo
echo "Launching controller..."
echo

osken-manager simple_switch.py
