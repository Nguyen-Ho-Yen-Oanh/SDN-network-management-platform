#!/usr/bin/env python3
"""
Ping Service - Ping trên Mininet đang chạy
"""
import subprocess
import re
import socket


class PingService:
    def __init__(self):
        self.ovs = None

    def set_ovs(self, ovs_service):
        self.ovs = ovs_service

    def _resolve_target(self, target):
        """Resolve target (hostname, IP, or host ID)"""
        if re.match(r'^h\w*\d+$', target):
            # Tìm IP của host
            if self.ovs:
                for h in self.ovs.get_hosts_from_mininet():
                    if h['id'] == target:
                        return h['ip'] if h['ip'] != 'N/A' else None
            return None
        if re.match(r'^\d{1,3}(\.\d{1,3}){3}$', target):
            return target
        try:
            return socket.gethostbyname(target)
        except socket.gaierror:
            return None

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

    def ping(self, src, dst, count=3):
        """Ping từ src đến dst"""
        dst_ip = self._resolve_target(dst)
        if not dst_ip:
            return {
                'success': False,
                'error': f'Could not resolve destination {dst}',
                'src': src,
                'dst': dst
            }

        output, err = self.run_in_host_ns(
            src, f'ping -c {count} -W 2 {dst_ip}', timeout=count * 3 + 5
        )
        if err:
            return {'success': False, 'error': err, 'src': src, 'dst': dst_ip}

        success = bool(re.search(r'\b0(\.0)?% packet loss\b', output))
        return {'success': success, 'output': output, 'src': src, 'dst': dst_ip}

    def ping_internet(self, host, target='8.8.8.8', count=3):
        """Ping ra Internet"""
        output, err = self.run_in_host_ns(
            host, f'ping -c {count} -W 2 {target}', timeout=count * 3 + 5
        )
        if err:
            return {'success': False, 'error': err, 'host': host, 'target': target}

        success = bool(re.search(r'\b0(\.0)?% packet loss\b', output))
        return {'success': success, 'output': output, 'host': host, 'target': target}
