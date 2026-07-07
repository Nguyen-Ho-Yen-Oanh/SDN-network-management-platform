from flask import Blueprint, jsonify
from services.ovs_service import OVSService

hosts_bp = Blueprint('hosts', __name__)
ovs = OVSService()

@hosts_bp.route('/api/hosts', methods=['GET'])
def get_hosts():
    try:
        # Lấy hosts từ Mininet
        hosts = ovs.get_hosts_from_mininet()
        
        # Lấy danh sách MAC bị block từ policies
        try:
            from shared import policies
            blocked_macs = policies.get('blocked_macs', [])
        except:
            blocked_macs = []
        
        # Cập nhật trạng thái
        for h in hosts:
            mac = h.get('mac', '')
            if mac in blocked_macs:
                h['status'] = 'blocked'
                h['status_label'] = 'Blocked'
            elif h.get('status') == 'online':
                h['status_label'] = 'Online'
            else:
                h['status_label'] = 'Offline'
        
        return jsonify({
            'success': True,
            'hosts': hosts,
            'total': len(hosts)
        })
    except Exception as e:
        print(f"Error in get_hosts: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'hosts': [],
            'total': 0
        }), 500