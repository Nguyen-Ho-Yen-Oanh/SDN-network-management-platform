from flask import Blueprint, jsonify
from services.ovs_service import OVSService
from shared import add_event_log

flows_bp = Blueprint('flows', __name__)
ovs = OVSService()

@flows_bp.route('/api/flows', methods=['GET'])
def get_flows():
    flows = ovs.get_flows()
    return jsonify({
        'success': True,
        'flows': flows,
        'total': len(flows)
    })

@flows_bp.route('/api/flows/clear', methods=['POST'])
def clear_flows():
    result = ovs.clear_flows()
    if result['success']:
        add_event_log('All flows cleared', 'warning')
    return jsonify(result)