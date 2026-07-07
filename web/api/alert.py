#!/usr/bin/env python3
"""
Alert API - Kiểm tra trạng thái hệ thống
"""
from flask import Blueprint, jsonify
from services.ovs_service import OVSService
from shared import add_event_log
import subprocess
import psutil

alert_bp = Blueprint('alert', __name__)
ovs = OVSService()

@alert_bp.route('/api/alerts/status', methods=['GET'])
def get_alerts():
    alerts = []
    
    try:
        # ============================================
        # 1. Lấy danh sách bridge THỰC TẾ (không cache)
        # ============================================
        result = subprocess.run(
            ['sudo', 'ovs-vsctl', 'list-br'],
            capture_output=True, text=True, timeout=5
        )
        actual_bridges = sorted(b for b in result.stdout.splitlines() if b.strip())
        
        # In ra log để debug
        print(f"DEBUG: actual_bridges = {actual_bridges}")
        
        # ============================================
        # 2. KIỂM TRA SWITCHES (so sánh với thực tế)
        # ============================================
        # Lấy bridges từ OVS Service (có thể có cache)
        cached_bridges = ovs.get_bridges()
        print(f"DEBUG: cached_bridges = {cached_bridges}")
        
        # Kiểm tra từng bridge trong cache
        for br in cached_bridges:
            # Nếu bridge không có trong danh sách thực tế -> offline
            if br not in actual_bridges:
                alerts.append({
                    'type': 'switch',
                    'id': br,
                    'status': 'offline',
                    'message': f'Switch {br} is offline!'
                })
                add_event_log(f'ALERT: Switch {br} is offline!', 'error')
        
        # ============================================
        # 3. KIỂM TRA HOSTS (ping thực tế)
        # ============================================
        hosts = ovs.get_hosts_from_mininet()
        for h in hosts:
            host_name = h['id']
            try:
                output, err = ovs.run_in_host_ns(host_name, 'ping -c 1 127.0.0.1 2>&1')
                if err or not output or '0% packet loss' not in output:
                    alerts.append({
                        'type': 'host',
                        'id': host_name,
                        'status': 'offline',
                        'message': f'Host {host_name} is offline!'
                    })
                    add_event_log(f'ALERT: Host {host_name} is offline!', 'error')
                else:
                    output2, _ = ovs.run_in_host_ns(host_name, f'ip link show {host_name}-eth0 2>&1')
                    if output2 and 'UP' not in output2:
                        alerts.append({
                            'type': 'host',
                            'id': host_name,
                            'status': 'interface_down',
                            'message': f'Host {host_name} interface is down!'
                        })
                        add_event_log(f'ALERT: Host {host_name} interface is down!', 'warning')
            except Exception as e:
                alerts.append({
                    'type': 'host',
                    'id': host_name,
                    'status': 'offline',
                    'message': f'Host {host_name} is offline!'
                })
                add_event_log(f'ALERT: Host {host_name} is offline!', 'error')
        
        # ============================================
        # 4. KIỂM TRA CONTROLLER
        # ============================================
        osken_running = False
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = ' '.join(proc.info['cmdline'] or [])
                    if 'osken-manager' in cmdline:
                        osken_running = True
                        break
                except:
                    pass
        except:
            pass
        
        if not osken_running:
            alerts.append({
                'type': 'controller',
                'id': 'controller',
                'status': 'offline',
                'message': 'SDN Controller is offline!'
            })
            add_event_log('ALERT: SDN Controller is offline!', 'error')
        
        # ============================================
        # 5. KIỂM TRA MININET
        # ============================================
        try:
            result = subprocess.run(
                ['ps', '-eo', 'args'],
                capture_output=True, text=True, timeout=5
            )
            if 'mininet:' not in result.stdout:
                alerts.append({
                    'type': 'mininet',
                    'id': 'mininet',
                    'status': 'offline',
                    'message': 'Mininet is not running!'
                })
                add_event_log('ALERT: Mininet is not running!', 'error')
        except:
            pass
        
    except Exception as e:
        print(f"Error checking alerts: {e}")
    
    return jsonify({
        'success': True,
        'alerts': alerts,
        'count': len(alerts)
    })