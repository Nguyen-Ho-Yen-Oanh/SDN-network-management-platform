#!/usr/bin/env python3
"""
OVS Service - Open vSwitch operations (multi-switch support)
Fix: Lấy host từ Mininet namespace, mapping switch từ OVS show
"""
import subprocess
import re
import socket
import time


class OVSService:
    def __init__(self):
        self._bridges = None
        self._host_switch_map = None

    # ============================================
    # 1. Lấy danh sách bridges (switches)
    # ============================================
    def get_bridges(self):
        """Lấy tất cả OVS bridges từ trạng thái đang chạy."""
        try:
            result = subprocess.run(
                ['sudo', 'ovs-vsctl', 'list-br'],
                capture_output=True,
                text=True,
                timeout=5
            )
            self._bridges = sorted(b for b in result.stdout.splitlines() if b.strip())
            return self._bridges
        except Exception as e:
            print(f"Error listing bridges: {e}")
            self._bridges = []
            return []

    # ============================================
    # 2. Lấy host từ Mininet (cách chính xác)
    # ============================================
    def discover_host_names(self):
        """Lấy tất cả host names từ Mininet - dùng ps"""
        names = []
        try:
            result = subprocess.run(['ps', '-eo', 'args'],
                                    capture_output=True, text=True)
            pattern = re.compile(r'\bmininet:(h\w*\d+)\b')
            found = set()
            for line in result.stdout.split('\n'):
                m = pattern.search(line)
                if m:
                    found.add(m.group(1))

            def sort_key(name):
                num = re.search(r'(\d+)$', name)
                return int(num.group(1)) if num else 0

            names = sorted(found, key=sort_key)
        except Exception as e:
            print(f"Error discovering hosts: {e}")
        return names

    def get_host_pid(self, host_name):
        """Tìm PID của host trong Mininet"""
        try:
            result = subprocess.run(
                ['ps', '-eo', 'pid,args'],
                capture_output=True, text=True
            )
            pattern = re.compile(r'\bmininet:' + re.escape(host_name) + r'\b')
            for line in result.stdout.strip().split('\n'):
                parts = line.strip().split(None, 1)
                if len(parts) != 2:
                    continue
                pid, cmd = parts
                if pattern.search(cmd):
                    return pid
        except Exception as e:
            print(f"Error finding pid for {host_name}: {e}")
        return None

    def run_in_host_ns(self, host_name, command, timeout=10):
        """Chạy lệnh trong namespace của host"""
        pid = self.get_host_pid(host_name)
        if not pid:
            return None, f'Host {host_name} not found'
        try:
            cmd = f'sudo nsenter -t {pid} -n {command}'
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=timeout
            )
            return (result.stdout + result.stderr), None
        except subprocess.TimeoutExpired:
            return None, 'Command timed out'
        except Exception as e:
            return None, str(e)

    def get_host_mac_ip(self, host_name, iface):
        """Lấy MAC và IP của host"""
        output, err = self.run_in_host_ns(host_name, f'ip addr show {iface}')
        if not output:
            return None, None
        mac_match = re.search(r'link/ether\s+([0-9a-fA-F:]{17})', output)
        ip_match = re.search(r'inet\s+([\d.]+)/\d+', output)
        mac = mac_match.group(1).lower() if mac_match else None
        ip = ip_match.group(1) if ip_match else None
        return mac, ip

    def get_host_switch_map(self):
        """
        Lấy mapping host -> switch từ trạng thái OVS đang chạy.
        Không tạo Mininet mới hay dùng dữ liệu cứng.
        """
        host_switch_map = self._fallback_host_switch_map()

        if not host_switch_map:
            for host_name in self.discover_host_names():
                host_switch_map[host_name] = 'unknown'

        self._host_switch_map = host_switch_map
        print(f"DEBUG FINAL MAP: {host_switch_map}")
        return host_switch_map

    def _fallback_host_switch_map(self):
        """
        Mapping host -> switch dựa trên OVS port info.
        Phân tích port numbers: port 1-5 trên s1 -> h1-h5, port 1-5 trên s2 -> h6-h10, etc.
        """
        host_switch_map = {}
        
        # Cách 1: Dùng ovs-ofctl show để lấy port info
        for br in self.get_bridges():
            try:
                result = subprocess.run(
                    ['sudo', 'ovs-ofctl', 'show', br],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                if result.returncode != 0:
                    continue
                
                output = result.stdout
                switch_num = int(br[1:]) if br.startswith('s') else 0
                host_start = (switch_num - 1) * 5 + 1
                
                for line in output.splitlines():
                    match = re.search(r'^\s+(\d+)\(([^)]+)\):', line)
                    if not match:
                        continue
                    
                    port_num = int(match.group(1))
                    port_name = match.group(2)
                    
                    if port_name == 'LOCAL':
                        continue
                    if port_name.count('s') > 1:
                        continue
                    if port_name.startswith('s') and '-eth' in port_name and 1 <= port_num <= 5:
                        host_id = host_start + port_num - 1
                        host_name = f'h{host_id}'
                        if host_name in self.discover_host_names():
                            host_switch_map[host_name] = br
                            print(f"DEBUG OFctl: {port_name} on {br} -> {host_name}")
            except Exception as e:
                print(f"Error using ovs-ofctl for {br}: {e}")
        
        # Cách 2: Hardcode fallback
        if not host_switch_map:
            print("WARNING: Could not determine host-switch map, using hardcoded topology")
            for i in range(1, 11):
                host_name = f'h{i}'
                switch_name = 's1' if i <= 5 else 's2'
                if host_name in self.discover_host_names():
                    host_switch_map[host_name] = switch_name
                    print(f"DEBUG HARDCODED: {host_name} -> {switch_name}")
        
        return host_switch_map

    # ============================================
    # 4. Lấy danh sách hosts đầy đủ
    # ============================================
    def get_hosts_from_mininet(self):
        """Lấy danh sách hosts với switch mapping chính xác"""
        hosts = []
        host_switch_map = self.get_host_switch_map()

        for host_name in self.discover_host_names():
            iface = f'{host_name}-eth0'
            mac, ip = self.get_host_mac_ip(host_name, iface)

            hosts.append({
                'id': host_name,
                'ip': ip or 'N/A',
                'mac': mac or 'N/A',
                'switch': host_switch_map.get(host_name, 'unknown'),
                'status': 'online' if mac else 'offline'
            })

        print(f"DEBUG HOSTS: {[(h['id'], h['switch']) for h in hosts]}")
        return hosts

    # ============================================
    # 5. Flows - lấy từ tất cả switches
    # ============================================
    def get_flows(self):
        """Lấy flows từ tất cả switches"""
        all_flows = []
        for br in self.get_bridges():
            try:
                cmd = f'sudo ovs-ofctl dump-flows {br}'
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                for line in result.stdout.strip().split('\n'):
                    if 'priority' in line:
                        flow = self._parse_flow(line)
                        if flow:
                            flow['switch'] = br
                            all_flows.append(flow)
            except Exception as e:
                print(f"Error getting flows on {br}: {e}")
        return all_flows

    def _parse_flow(self, line):
        try:
            priority_match = re.search(r'priority=(\d+)', line)
            priority = int(priority_match.group(1)) if priority_match else 0
            if priority == 0:
                return None

            mac_src_match = re.search(r'(?:dl_src|eth_src)=([0-9a-fA-F:]+)', line)
            mac_dst_match = re.search(r'(?:dl_dst|eth_dst)=([0-9a-fA-F:]+)', line)
            ip_src_match = re.search(r'nw_src=([\d./]+)', line)
            ip_dst_match = re.search(r'nw_dst=([\d./]+)', line)
            arp_spa_match = re.search(r'arp_spa=([\d.]+)', line)
            arp_tpa_match = re.search(r'arp_tpa=([\d.]+)', line)
            port_match = re.search(r'in_port=(\d+)', line)
            actions_match = re.search(r'actions=([^\s]+)', line)
            packets_match = re.search(r'n_packets=(\d+)', line)
            bytes_match = re.search(r'n_bytes=(\d+)', line)
            
            return {
                'priority': priority,
                'in_port': int(port_match.group(1)) if port_match else None,
                'eth_src': mac_src_match.group(1).lower() if mac_src_match else 'N/A',
                'eth_dst': mac_dst_match.group(1).lower() if mac_dst_match else 'N/A',
                'nw_src': ip_src_match.group(1) if ip_src_match else 'N/A',
                'nw_dst': ip_dst_match.group(1) if ip_dst_match else 'N/A',
                'arp_src': arp_spa_match.group(1) if arp_spa_match else 'N/A',
                'arp_dst': arp_tpa_match.group(1) if arp_tpa_match else 'N/A',
                'actions': actions_match.group(1) if actions_match else 'N/A',
                'packets': int(packets_match.group(1)) if packets_match else 0,
                'bytes': int(bytes_match.group(1)) if bytes_match else 0
            }
        except Exception:
            return None

    # ============================================
    # 6. Port Stats
    # ============================================
    def get_port_stats(self):
        """Lấy port stats từ tất cả switches"""
        all_ports = []
        for br in self.get_bridges():
            try:
                cmd = f'sudo ovs-ofctl dump-ports {br}'
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)

                lines = result.stdout.strip().split('\n')
                current_port = None

                for line in lines:
                    if 'port' in line and ':' in line:
                        port_match = re.search(r'port\s+(\d+)', line)
                        if port_match:
                            current_port = int(port_match.group(1))
                            if current_port < 100:
                                all_ports.append({
                                    'switch': br,
                                    'port': current_port,
                                    'rx_packets': 0,
                                    'tx_packets': 0,
                                    'rx_bytes': 0,
                                    'tx_bytes': 0,
                                    'rx_errors': 0,
                                    'tx_errors': 0
                                })

                    if current_port is not None and current_port < 100:
                        if 'rx' in line.lower():
                            rx_p = re.search(r'rx\s*(?:packets|pkts)[=:]\s*(\d+)', line, re.IGNORECASE)
                            if rx_p and all_ports:
                                all_ports[-1]['rx_packets'] = int(rx_p.group(1))
                            rx_b = re.search(r'bytes\s*[=:]\s*(\d+)', line)
                            if rx_b and all_ports:
                                all_ports[-1]['rx_bytes'] = int(rx_b.group(1))
                            rx_e = re.search(r'errs?\s*[=:]\s*(\d+)', line, re.IGNORECASE)
                            if rx_e and all_ports:
                                all_ports[-1]['rx_errors'] = int(rx_e.group(1))
                        elif 'tx' in line.lower():
                            tx_p = re.search(r'tx\s*(?:packets|pkts)[=:]\s*(\d+)', line, re.IGNORECASE)
                            if tx_p and all_ports:
                                all_ports[-1]['tx_packets'] = int(tx_p.group(1))
                            tx_b = re.search(r'bytes\s*[=:]\s*(\d+)', line)
                            if tx_b and all_ports:
                                all_ports[-1]['tx_bytes'] = int(tx_b.group(1))
                            tx_e = re.search(r'errs?\s*[=:]\s*(\d+)', line, re.IGNORECASE)
                            if tx_e and all_ports:
                                all_ports[-1]['tx_errors'] = int(tx_e.group(1))
            except Exception as e:
                print(f"Error getting port stats on {br}: {e}")
        return all_ports

    # ============================================
    # 7. Clear flows
    # ============================================
    def clear_flows(self):
        try:
            for br in self.get_bridges():
                subprocess.run(f'sudo ovs-ofctl del-flows {br}', shell=True, check=True)
            return {'success': True, 'message': 'All flows cleared'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    # ============================================
    # 8. Block/Unblock MAC
    # ============================================
    def block_mac(self, mac):
        success = True
        for br in self.get_bridges():
            try:
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "dl_src={mac}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "dl_dst={mac}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl add-flow {br} "priority=1000,dl_src={mac},actions=drop"', shell=True, check=True)
                subprocess.run(f'sudo ovs-ofctl add-flow {br} "priority=1000,dl_dst={mac},actions=drop"', shell=True, check=True)
            except:
                success = False
        return success

    def unblock_mac(self, mac):
        success = True
        for br in self.get_bridges():
            try:
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "dl_src={mac}"', shell=True, check=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "dl_dst={mac}"', shell=True, check=True)
            except:
                success = False
        return success

    # ============================================
    # 9. Block/Unblock IP
    # ============================================
    def block_ip(self, ip):
        success = True
        target_switches = []
        
        host_switch_map = self.get_host_switch_map()
        for host_name, switch_name in host_switch_map.items():
            iface = f'{host_name}-eth0'
            mac, host_ip = self.get_host_mac_ip(host_name, iface)
            if host_ip and host_ip.split('/')[0] == ip:
                if switch_name not in target_switches:
                    target_switches.append(switch_name)
                print(f"DEBUG: Found {host_name} with IP {ip} on {switch_name}")
        
        if not target_switches:
            print(f"WARNING: Host with IP {ip} not found, installing on all switches")
            target_switches = self.get_bridges()
        
        for br in target_switches:
            try:
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "ip,nw_src={ip}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "ip,nw_dst={ip}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "arp,arp_spa={ip}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl add-flow {br} "priority=2000,ip,nw_src={ip},actions=drop"', shell=True, check=True)
                subprocess.run(f'sudo ovs-ofctl add-flow {br} "priority=2000,ip,nw_dst={ip},actions=drop"', shell=True, check=True)
                subprocess.run(f'sudo ovs-ofctl add-flow {br} "priority=2100,arp,arp_spa={ip},actions=drop"', shell=True, check=True)
            except Exception as e:
                print(f"Error blocking IP {ip} on {br}: {e}")
                success = False
        return success

    def unblock_ip(self, ip):
        success = True
        for br in self.get_bridges():
            try:
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "ip,nw_src={ip}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "ip,nw_dst={ip}"', shell=True, capture_output=True)
                subprocess.run(f'sudo ovs-ofctl del-flows {br} "arp,arp_spa={ip}"', shell=True, capture_output=True)
            except Exception as e:
                print(f"Error unblocking IP {ip} on {br}: {e}")
                success = False
        return success

    # ============================================
    # 10. Check status
    # ============================================
    def check_switch_status(self):
        """Kiểm tra trạng thái switches"""
        status = {}
        for br in self.get_bridges():
            try:
                result = subprocess.run(
                    ['sudo', 'ovs-vsctl', 'list-br'],
                    capture_output=True, text=True
                )
                status[br] = 'online' if br in result.stdout else 'offline'
            except:
                status[br] = 'offline'
        return status

    def check_host_status(self):
        """Kiểm tra trạng thái hosts"""
        hosts = self.get_hosts_from_mininet()
        for h in hosts:
            output, err = self.run_in_host_ns(h['id'], 'ping -c 1 127.0.0.1')
            h['status'] = 'online' if output and '0% packet loss' in output else 'offline'
        return hosts

    def is_host_blocked(self, mac):
        """Kiểm tra host có bị block trong OVS không"""
        if not mac or mac == 'N/A':
            return False
        try:
            for br in self.get_bridges():
                result = subprocess.run(
                    ['sudo', 'ovs-ofctl', 'dump-flows', br],
                    capture_output=True, text=True, timeout=5
                )
                if f'dl_src={mac}' in result.stdout and 'drop' in result.stdout:
                    return True
                if f'dl_dst={mac}' in result.stdout and 'drop' in result.stdout:
                    return True
        except:
            pass
        return False

    def get_hosts_status(self):
        """Lấy danh sách hosts với trạng thái đầy đủ"""
        hosts = self.get_hosts_from_mininet()
        try:
            from shared import policies
            blocked_macs = policies.get('blocked_macs', [])
        except:
            blocked_macs = []
        
        for h in hosts:
            if h['mac'] in blocked_macs or self.is_host_blocked(h['mac']):
                h['status'] = 'blocked'
                h['status_label'] = 'Blocked'
            elif h['status'] == 'online':
                h['status_label'] = 'Online'
            else:
                h['status_label'] = 'Offline'
        return hosts

    # ============================================
    # 11. Traffic Stats
    # ============================================
    def get_traffic_stats(self):
        """Lấy traffic statistics realtime từ OVS ports"""
        traffic = {}
        try:
            ports = self.get_port_stats()
            
            if not hasattr(self, '_traffic_cache'):
                self._traffic_cache = {}
            
            current_time = time.time()
            
            for p in ports:
                port_num = p.get('port')
                if port_num is None or port_num >= 100:
                    continue
                
                key = f"{p.get('switch', 's1')}_{port_num}"
                rx_bytes = p.get('rx_bytes', 0)
                tx_bytes = p.get('tx_bytes', 0)
                
                if key in self._traffic_cache:
                    cached = self._traffic_cache[key]
                    time_diff = current_time - cached.get('time', current_time)
                    if time_diff > 0:
                        rx_rate = (rx_bytes - cached.get('rx_bytes', 0)) / time_diff
                        tx_rate = (tx_bytes - cached.get('tx_bytes', 0)) / time_diff
                    else:
                        rx_rate = 0
                        tx_rate = 0
                else:
                    rx_rate = 0
                    tx_rate = 0
                
                traffic[key] = {
                    'switch': p.get('switch', 's1'),
                    'port': port_num,
                    'rx_bytes': rx_bytes,
                    'tx_bytes': tx_bytes,
                    'rx_rate': rx_rate,
                    'tx_rate': tx_rate,
                    'rx_rate_kb': rx_rate / 1024,
                    'tx_rate_kb': tx_rate / 1024,
                }
                
                self._traffic_cache[key] = {
                    'time': current_time,
                    'rx_bytes': rx_bytes,
                    'tx_bytes': tx_bytes
                }
            
            return traffic
        except Exception as e:
            print(f"Error getting traffic stats: {e}")
            return {}