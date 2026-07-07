from flask import Blueprint, jsonify, request
import re
import socket
import subprocess
from services.ovs_service import OVSService
from shared import policies, add_event_log

policies_bp = Blueprint('policies', __name__)
ovs = OVSService()
MAC_RE = re.compile(r'^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$')

@policies_bp.route('/api/policies', methods=['GET'])
def get_policies():
    # Sync với OVS
    try:
        blocked_macs_from_ovs = []
        for br in ovs.get_bridges():
            result = subprocess.run(['sudo', 'ovs-ofctl', 'dump-flows', br],
                                    capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'priority=1000' in line and 'drop' in line:
                    mac_match = re.search(r'(?:dl_src|eth_src)=([0-9a-fA-F:]+)', line)
                    if mac_match:
                        mac = mac_match.group(1).lower()
                        if mac not in blocked_macs_from_ovs:
                            blocked_macs_from_ovs.append(mac)

        for mac in blocked_macs_from_ovs:
            if mac not in policies['blocked_macs']:
                policies['blocked_macs'].append(mac)
        for mac in policies['blocked_macs'][:]:
            if mac not in blocked_macs_from_ovs:
                policies['blocked_macs'].remove(mac)
    except Exception as e:
        print(f"Error syncing policies: {e}")

    return jsonify({
        'success': True,
        'blocked_macs': policies['blocked_macs'],
        'blocked_ips': policies['blocked_ips'],
        'blocked_domains': policies['blocked_domains']
    })

@policies_bp.route('/api/block/mac', methods=['POST'])
def block_mac():
    data = request.json or {}
    mac = (data.get('mac') or '').strip().lower()

    if not mac:
        return jsonify({'status': 'error', 'message': 'MAC required'})
    if not MAC_RE.match(mac):
        return jsonify({'status': 'error', 'message': 'Invalid MAC format'})
    if not ovs.get_bridges():
        return jsonify({'status': 'error', 'message': 'No switches found'})

    if ovs.block_mac(mac):
        if mac not in policies['blocked_macs']:
            policies['blocked_macs'].append(mac)
        add_event_log(f'Blocked MAC: {mac}', 'warning')
        return jsonify({'status': 'success', 'message': f'Blocked {mac}'})
    return jsonify({'status': 'error', 'message': 'Failed to block MAC'})

@policies_bp.route('/api/unblock/mac', methods=['POST'])
def unblock_mac():
    data = request.json or {}
    mac = (data.get('mac') or '').strip().lower()

    if not mac:
        return jsonify({'status': 'error', 'message': 'MAC required'})

    if ovs.unblock_mac(mac):
        if mac in policies['blocked_macs']:
            policies['blocked_macs'].remove(mac)
        add_event_log(f'Unblocked MAC: {mac}', 'info')
        return jsonify({'status': 'success', 'message': f'Unblocked {mac}'})
    return jsonify({'status': 'error', 'message': 'Failed to unblock MAC'})

@policies_bp.route('/api/block/ip', methods=['POST'])
def block_ip():
    data = request.json or {}
    ip = (data.get('ip') or '').strip()
    if not ip:
        return jsonify({'status': 'error', 'message': 'IP required'})

    if ovs.block_ip(ip):
        if ip not in policies['blocked_ips']:
            policies['blocked_ips'].append(ip)
        add_event_log(f'Blocked IP: {ip}', 'warning')
        return jsonify({'status': 'success', 'message': f'Blocked IP {ip}'})
    return jsonify({'status': 'error', 'message': 'Failed to block IP'})

@policies_bp.route('/api/unblock/ip', methods=['POST'])
def unblock_ip():
    data = request.json or {}
    ip = (data.get('ip') or '').strip()
    if not ip:
        return jsonify({'status': 'error', 'message': 'IP required'})

    if ovs.unblock_ip(ip):
        if ip in policies['blocked_ips']:
            policies['blocked_ips'].remove(ip)
        add_event_log(f'Unblocked IP: {ip}', 'info')
        return jsonify({'status': 'success', 'message': f'Unblocked IP {ip}'})
    return jsonify({'status': 'error', 'message': 'Failed to unblock IP'})

@policies_bp.route('/api/block/domain', methods=['POST'])
def block_domain():
    data = request.json or {}
    domain = (data.get('domain') or '').strip()
    if not domain:
        return jsonify({'status': 'error', 'message': 'Domain required'})

    try:
        resolved_ip = socket.gethostbyname(domain)
    except socket.gaierror:
        return jsonify({'status': 'error', 'message': f'Could not resolve {domain}'})

    if ovs.block_ip(resolved_ip):
        policies['blocked_domains'].append({'domain': domain, 'resolved_ip': resolved_ip})
        if resolved_ip not in policies['blocked_ips']:
            policies['blocked_ips'].append(resolved_ip)
        add_event_log(f'Blocked domain: {domain} ({resolved_ip})', 'warning')
        return jsonify({
            'status': 'success',
            'message': f'Blocked {domain} via IP {resolved_ip}'
        })
    return jsonify({'status': 'error', 'message': 'Failed to block domain'})
# ... (giữ nguyên phần từ đầu đến hàm block_domain() đầu tiên)

# Chỉ giữ hàm unblock_domain
@policies_bp.route('/api/unblock/domain', methods=['POST'])
def unblock_domain():
    data = request.json or {}
    domain = (data.get('domain') or '').strip()
    if not domain:
        return jsonify({'status': 'error', 'message': 'Domain required'})

    for d in policies['blocked_domains'][:]:
        if d['domain'] == domain:
            if d['resolved_ip'] in policies['blocked_ips']:
                policies['blocked_ips'].remove(d['resolved_ip'])
            ovs.unblock_ip(d['resolved_ip'])
            policies['blocked_domains'].remove(d)
            add_event_log(f'Unblocked domain: {domain}', 'info')
            return jsonify({'status': 'success', 'message': f'Unblocked domain {domain}'})

    return jsonify({'status': 'error', 'message': 'Domain not found'})