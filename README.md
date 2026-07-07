🇺🇸 English | [🇻🇳 Tiếng Việt](README.vi.md)
<p align="center">
  <h1 align="center">🚀 SDN Network Management Platform</h1>

  <p align="center">
    A centralized Software Defined Networking (SDN) platform for network monitoring, visualization and security policy management using OpenFlow 1.3, OS-Ken Controller and Flask.
  </p>

  <p align="center">

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web_Framework-black?logo=flask)
![OS-Ken](https://img.shields.io/badge/OS--Ken-SDN_Controller-red)
![OpenFlow](https://img.shields.io/badge/OpenFlow-1.3-orange)
![Open_vSwitch](https://img.shields.io/badge/Open_vSwitch-OVS-success)
![Mininet](https://img.shields.io/badge/Mininet-Network_Emulator-green)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-E95420?logo=ubuntu)
![License](https://img.shields.io/badge/License-MIT-brightgreen)

  </p>

</p>

---

# 📖 Overview

This project presents a complete **Software Defined Networking (SDN)** management platform developed for Cloud Computing research.

Unlike traditional SDN laboratory exercises that focus only on topology creation or packet forwarding, this project integrates:

- 🌐 SDN Controller
- 📊 Real-time Network Monitoring
- 🔒 Security Policy Management
- 🖥 Interactive Web Dashboard
- 📡 OpenFlow Communication
- ⚡ RESTful APIs
- 🐳 Docker Status Monitoring

The platform allows administrators to visualize network topology, inspect OpenFlow flow tables, monitor hosts and switch statistics, perform connectivity tests, and dynamically enforce security policies such as MAC/IP/Domain blocking.

---

# 🖼 Dashboard Preview

<p align="center">
<img src="images/dashboard-overview.png" width="1000">
</p>

---

# ✨ Key Features

## 🌐 SDN Infrastructure

- OpenFlow 1.3 Controller
- Open vSwitch Integration
- Mininet Network Emulation
- Multi-switch Topology
- NAT Internet Connectivity

---

## 📊 Network Monitoring

- Dashboard Overview
- Live Host Monitoring
- Flow Table Inspection
- Port Statistics
- Traffic Monitoring
- Docker Status
- Controller Status

---

## 🔒 Security

- MAC Address Blocking
- IP Address Blocking
- Domain Filtering
- Dynamic Policy Update
- Runtime Rule Management

---

## ⚙️ Management

- REST API Architecture
- Ping Utility
- Network Visualization
- Switch Discovery
- Host Discovery

---

# 🏗 System Architecture

<p align="center">
<img src="images/architecture.png" width="900">
</p>

The platform consists of five major layers:

| Layer | Description |
|---------|-------------|
| Web Dashboard | User Interface |
| REST API | Communication Layer |
| Service Layer | Business Logic |
| OS-Ken Controller | SDN Control Plane |
| Mininet + OVS | Data Plane |

---

# 🌍 Network Topology

<p align="center">
<img src="images/topology.png" width="850">
</p>

Topology Information

- 2 OpenFlow Switches
- 10 Virtual Hosts
- NAT Gateway
- Internet Connectivity
- Centralized Controller

---

# 📸 Screenshots

## Dashboard

<p align="center">
<img src="images/dashboard-overview.png">
</p>

---

## Flow Table

<p align="center">
<img src="images/flow-table.png">
</p>

Administrators can inspect:

- Match Rules
- Actions
- Priority
- Packet Counter
- Duration
- Flow Entries

---

## Host Monitoring

<p align="center">
<img src="images/host-monitor.png">
</p>

Features:

- Online Status
- Host Name
- IP Address
- MAC Address

---

## Port Statistics

<p align="center">
<img src="images/port-statistics.png">
</p>

Monitoring includes

- RX Packets
- TX Packets
- RX Bytes
- TX Bytes
- Packet Errors
- Dropped Packets

---

## Security Policies

<p align="center">
<img src="images/security-policies.png">
</p>

The dashboard allows administrators to

- Block MAC Address
- Block IP Address
- Block Domain
- Remove Existing Policies

without restarting the SDN controller.

---

# 📂 Project Structure

```text
SDN-PROJECT
│
├── controller/
│   └── simple_switch.py
│
├── topology/
│   └── run-nat.py
│
├── web/
│   ├── api/
│   ├── services/
│   ├── static/
│   ├── templates/
│   ├── app.py
│   └── shared.py
│
├── images/
├── docs/
│
├── requirements.txt
├── cleanup.sh
├── start-controller.sh
├── start-network.sh
└── README.md
```

---

# 🧩 REST API Modules

| Module | Description |
|---------|-------------|
| Dashboard | Dashboard Overview |
| Controller | Controller Information |
| Topology | Network Topology |
| Hosts | Host Discovery |
| Flows | Flow Table |
| Ports | Port Statistics |
| Traffic | Traffic Monitoring |
| Policies | Security Policy |
| Ping | Connectivity Test |
| Docker | Docker Status |
| Alert | Alert Information |
| System | System Information |

---

# 💻 Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend Development |
| Flask | Web Framework |
| HTML | User Interface |
| CSS | Styling |
| JavaScript | Interactive Dashboard |
| OS-Ken | SDN Controller |
| OpenFlow 1.3 | Southbound Protocol |
| Open vSwitch | Virtual Switch |
| Mininet | Network Emulator |
| VMware Workstation | Virtualization Platform |
| Ubuntu 22.04 | Operating System |

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/sdn-network-management-platform.git
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Start Controller

```bash
./start-controller.sh
```

---

## Create Network

```bash
./start-network.sh
```

---

## Launch Dashboard

```bash
python web/app.py
```

Open browser

```
http://localhost:5000
```

---
# 📚 What I Learned
Through this project, I gained practical experience in:
- Software Defined Networking (SDN)
- OpenFlow Protocol
- Open vSwitch Configuration
- Network Virtualization
- RESTful API Development
- Flask Web Development
- Linux Administration
- VMware Virtualization
- Network Monitoring
- Security Policy Management
- Cloud Computing Concepts

---
# 🚀 Future Improvements
- User Authentication
- Role-based Access Control
- Prometheus Integration
- Grafana Dashboard
- Database Logging
- VLAN Configuration
- Multi-controller Architecture
- OpenStack Integration

---
# 👨‍💻 Author
**Nguyen Ho Yen Oanh**
Computer Networks and Data Communications
Ho Chi Minh City University of Transport

---
⭐ If you find this project interesting, feel free to give it a star!