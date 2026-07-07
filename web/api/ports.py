from flask import Blueprint, jsonify
from services.ovs_service import OVSService

ports_bp = Blueprint('ports', __name__)
ovs = OVSService()

@ports_bp.route('/api/ports', methods=['GET'])
def get_ports():
    ports = ovs.get_port_stats()
    return jsonify({
        'success': True,
        'ports': ports
    })