from flask import Blueprint, jsonify, request
import psutil
from datetime import datetime
from shared import event_logs, add_event_log

system_bp = Blueprint('system', __name__)

@system_bp.route('/api/system/info')
def get_system_info():
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time

        return jsonify({
            'success': True,
            'system': {
                'cpu': {'percent': cpu_percent, 'count': psutil.cpu_count()},
                'memory': {
                    'total': round(mem.total / (1024**3), 2),
                    'used': round(mem.used / (1024**3), 2),
                    'percent': mem.percent
                },
                'disk': {
                    'total': round(disk.total / (1024**3), 2),
                    'used': round(disk.used / (1024**3), 2),
                    'percent': disk.percent
                },
                'uptime': str(uptime).split('.')[0]
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@system_bp.route('/api/system/logs')
def get_system_logs():
    return jsonify({
        'success': True,
        'logs': event_logs[-50:]
    })

@system_bp.route('/api/system/log', methods=['POST'])
def add_system_log():
    data = request.json or {}
    message = data.get('message', '')
    level = data.get('level', 'info')
    add_event_log(message, level)
    return jsonify({'success': True})