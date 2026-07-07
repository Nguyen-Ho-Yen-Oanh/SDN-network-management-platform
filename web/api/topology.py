from flask import Blueprint, jsonify
from services.ovs_service import OVSService

topology_bp = Blueprint('topology', __name__)
ovs = OVSService()

@topology_bp.route('/api/topology', methods=['GET'])
def get_topology():
    hosts = ovs.get_hosts_from_mininet()
    switches = ovs.get_bridges()

    nodes = [{'id': s, 'type': 'switch'} for s in switches]
    for h in hosts:
        nodes.append({
            'id': h['id'],
            'type': 'host',
            'ip': h['ip'],
            'mac': h['mac'],
            'switch': h.get('switch', 'unknown')
        })

    links = []
    for h in hosts:
        sw = h.get('switch', 'unknown')
        if sw != 'unknown' and sw in switches:
            links.append({'source': h['id'], 'target': sw, 'type': 'host'})
        elif switches:
            links.append({'source': h['id'], 'target': switches[0], 'type': 'host'})

    if len(switches) > 1:
        for i in range(len(switches) - 1):
            links.append({
                'source': switches[i],
                'target': switches[i + 1],
                'type': 'trunk'
            })

    return jsonify({
        'success': True,
        'topology': {'nodes': nodes, 'links': links}
    })