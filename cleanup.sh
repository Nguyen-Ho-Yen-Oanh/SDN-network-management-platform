#!/bin/bash

echo "======================================"
echo " SDN PROJECT CLEANUP"
echo "======================================"

echo
echo "[1] Stop Mininet"
sudo mn -c

echo
echo "[2] Stop OSKen Controller"
sudo pkill -f osken-manager

echo
echo "[3] Delete OVS Bridges"
sudo ovs-vsctl --if-exists del-br s1

echo
echo "[4] Flush iptables"
sudo iptables -F
sudo iptables -t nat -F
sudo iptables -t mangle -F

echo
echo "[5] Enable IP Forward"
sudo sysctl -w net.ipv4.ip_forward=1

echo
echo "[6] Remove temporary files"
sudo rm -rf /tmp/vconn*
sudo rm -rf /tmp/*.log
sudo rm -rf /tmp/*.out

echo
echo "======================================"
echo " Cleanup completed successfully!"
echo "======================================"
