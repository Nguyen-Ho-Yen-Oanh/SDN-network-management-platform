from flask import Blueprint, jsonify, request
from services.ping_service import PingService
from shared import add_event_log

ping_bp = Blueprint('ping', __name__)
ping_service = PingService()

@ping_bp.route('/api/ping', methods=['POST'])
def ping_host():
    data = request.json or {}
    src = data.get('src', 'h1')
    dst = data.get('dst', 'h2')

    add_event_log(f'Ping {src} -> {dst}', 'info')
    result = ping_service.ping(src, dst, count=3)
    return jsonify(result)

@ping_bp.route('/api/ping/internet', methods=['POST'])
def ping_internet():
    data = request.json or {}
    host = data.get('host', 'h1')
    target = data.get('target', '8.8.8.8')

    add_event_log(f'Ping {host} -> {target} (Internet)', 'info')
    result = ping_service.ping_internet(host, target, count=3)
    return jsonify(result)