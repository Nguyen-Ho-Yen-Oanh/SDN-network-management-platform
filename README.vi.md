<h1 align="center">
🚀 Nền tảng Quản lý Mạng SDN
</h1>

<p align="center">
Một nền tảng quản lý và giám sát mạng dựa trên kiến trúc <b>Software Defined Networking (SDN)</b>, sử dụng OpenFlow 1.3, OS-Ken Controller, Open vSwitch, Mininet và Flask Dashboard.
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

---

# 📖 Giới thiệu

Đây là dự án mô phỏng và xây dựng một **hệ thống quản lý mạng SDN hoàn chỉnh**, được phát triển trong môn học **Cloud Computing**.

Không giống các bài thực hành SDN thông thường chỉ dừng lại ở việc tạo topology hoặc thực hiện lệnh `pingall`, hệ thống này xây dựng một **Dashboard Web** cho phép quản trị viên giám sát và quản lý toàn bộ mạng theo thời gian thực thông qua **OS-Ken Controller**.

Dự án tích hợp nhiều thành phần trong cùng một hệ thống như:

- 🌐 Điều khiển mạng tập trung bằng SDN Controller
- 📊 Giám sát trạng thái mạng theo thời gian thực
- 📡 Theo dõi Flow Table của OpenFlow
- 🖥 Dashboard Web trực quan
- 🔒 Quản lý chính sách bảo mật
- ⚡ RESTful API
- 🐳 Theo dõi trạng thái Docker
- 🌍 Kết nối Internet thông qua NAT

---

# 🖼 Giao diện hệ thống

<p align="center">
<img src="images/dashboard-overview.png" width="1000">
</p>

Dashboard cung cấp cái nhìn tổng quan về toàn bộ hệ thống mạng, giúp người quản trị dễ dàng theo dõi trạng thái Controller, Switch, Host và các thông số quan trọng.

---

# ✨ Chức năng chính

## 🌐 Quản lý hạ tầng SDN

- Điều khiển mạng bằng OS-Ken Controller
- Giao tiếp OpenFlow 1.3
- Mô phỏng mạng bằng Mininet
- Open vSwitch
- Topology nhiều Switch
- NAT Gateway kết nối Internet

---

## 📊 Giám sát hệ thống

- Dashboard tổng quan
- Theo dõi Host
- Theo dõi Flow Table
- Thống kê Port
- Giám sát lưu lượng mạng
- Trạng thái Docker
- Trạng thái Controller

---

## 🔒 Chính sách bảo mật

- Chặn địa chỉ MAC
- Chặn địa chỉ IP
- Chặn Domain
- Thêm/Xóa chính sách động
- Áp dụng ngay mà không cần khởi động lại Controller

---

## ⚙ Quản trị mạng

- REST API
- Kiểm tra kết nối Ping
- Hiển thị Topology
- Quản lý Switch
- Quản lý Host

---

# 🏗 Kiến trúc hệ thống

<p align="center">
<img src="images/architecture.png" width="900">
</p>

Hệ thống được chia thành 5 lớp chính:

| Thành phần | Vai trò |
|------------|----------|
| Dashboard | Giao diện quản trị |
| REST API | Trung gian giao tiếp |
| Service Layer | Xử lý nghiệp vụ |
| OS-Ken Controller | Điều khiển mạng |
| Mininet + Open vSwitch | Mặt phẳng dữ liệu |

---

# 🌍 Topology mạng

<p align="center">
<img src="images/topology.png" width="850">
</p>

Mô hình mạng gồm:

- 02 OpenFlow Switch
- 10 Host
- NAT Gateway
- Internet
- 01 OS-Ken Controller

---

# 📸 Hình ảnh minh họa

## Dashboard

<p align="center">
<img src="images/dashboard-overview.png">
</p>

Dashboard hiển thị:

- Thông tin Controller
- Docker
- Host
- Switch
- Thống kê hệ thống

---

## Flow Table

<p align="center">
<img src="images/flow-table.png">
</p>

Cho phép theo dõi:

- Match Rule
- Action
- Priority
- Packet Counter
- Flow Entry
- Duration

---

## Host Monitor

<p align="center">
<img src="images/host-monitor.png">
</p>

Theo dõi:

- Trạng thái Host
- Địa chỉ IP
- Địa chỉ MAC
- Tình trạng kết nối

---

## Port Statistics

<p align="center">
<img src="images/port-statistics.png">
</p>

Hiển thị:

- RX Packet
- TX Packet
- RX Byte
- TX Byte
- Packet Error
- Packet Drop

---

## Chính sách bảo mật

<p align="center">
<img src="images/security-policies.png">
</p>

Dashboard cho phép:

- Chặn MAC
- Chặn IP
- Chặn Domain
- Xóa Policy
- Cập nhật Rule theo thời gian thực

---

# 📂 Cấu trúc dự án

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

# 🔌 Các module API

| Module | Chức năng |
|----------|-----------|
| Dashboard | Thông tin tổng quan |
| Controller | Trạng thái Controller |
| Topology | Topology mạng |
| Hosts | Danh sách Host |
| Flows | Flow Table |
| Ports | Thống kê Port |
| Traffic | Giám sát lưu lượng |
| Policies | Chính sách bảo mật |
| Ping | Kiểm tra kết nối |
| Docker | Trạng thái Docker |
| Alert | Cảnh báo |
| System | Thông tin hệ thống |

---

# 💻 Công nghệ sử dụng

| Công nghệ | Vai trò |
|------------|----------|
| Python | Ngôn ngữ lập trình |
| Flask | Xây dựng Dashboard |
| HTML/CSS/JavaScript | Giao diện Web |
| OS-Ken | SDN Controller |
| OpenFlow 1.3 | Giao thức điều khiển |
| Open vSwitch | Switch ảo |
| Mininet | Mô phỏng mạng |
| Ubuntu | Hệ điều hành |
| VMware Workstation | Nền tảng ảo hóa |

---

# 🚀 Hướng dẫn cài đặt

### Clone dự án

```bash
git clone https://github.com/TEN_GITHUB/sdn-network-management-platform.git
```

### Cài đặt thư viện

```bash
pip install -r requirements.txt
```

---

# ▶ Khởi chạy hệ thống

Khởi động Controller

```bash
./start-controller.sh
```

Khởi tạo Topology

```bash
./start-network.sh
```

Chạy Dashboard

```bash
python web/app.py
```

Truy cập:

```
http://localhost:5000
```

---

# 🎯 Kiến thức đạt được

Thông qua dự án này, mình đã có cơ hội thực hành và hiểu rõ hơn về:

- Kiến trúc Software Defined Networking (SDN)
- Giao thức OpenFlow
- Open vSwitch
- Mininet
- Xây dựng SDN Controller
- Phát triển RESTful API
- Flask Web Framework
- Giám sát hệ thống mạng
- Chính sách bảo mật mạng
- Linux
- VMware
- Cloud Computing

---

# 🔮 Hướng phát triển

Trong tương lai, dự án có thể mở rộng thêm:

- Đăng nhập và phân quyền người dùng
- Quản lý VLAN
- Hỗ trợ nhiều Controller
- Tích hợp Prometheus
- Dashboard Grafana
- Lưu lịch sử vào Database
- Gửi cảnh báo Email/Telegram
- Tích hợp OpenStack

---

# 👨‍💻 Tác giả

**Nguyễn Hồ Yến Oanh**

Chuyên ngành Mạng máy tính và Truyền thông dữ liệu

Trường Đại học Giao thông Vận tải TP. Hồ Chí Minh

---

⭐ Nếu bạn thấy dự án hữu ích hoặc thú vị, hãy để lại một **Star ⭐** để ủng hộ nhé!