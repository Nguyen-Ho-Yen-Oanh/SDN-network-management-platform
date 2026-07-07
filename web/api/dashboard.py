from flask import Blueprint, jsonify
import time
from services.ovs_service import OVSService

dashboard_bp = Blueprint('dashboard', __name__)
ovs = OVSService()

@dashboard_bp.route('/api/dashboard/stats')
def get_dashboard_stats():
    flows = ovs.get_flows()
    hosts = ovs.get_hosts_from_mininet()
    switches = ovs.get_bridges()

    total_packets = sum(f.get('packets', 0) for f in flows)
    total_bytes = sum(f.get('bytes', 0) for f in flows)

    return jsonify({
        'success': True,
        'stats': {
            'active_flows': len([f for f in flows if f.get('packets', 0) > 0]),
            'total_packets': total_packets,
            'total_bytes': total_bytes,
            'total_hosts': len(hosts),
            'total_switches': len(switches),
            'last_update': time.strftime('%H:%M:%S')
        }
    })