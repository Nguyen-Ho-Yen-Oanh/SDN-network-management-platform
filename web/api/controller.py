from flask import Blueprint, jsonify
import subprocess
import psutil

controller_bp = Blueprint('controller', __name__)

@controller_bp.route('/api/controller/status', methods=['GET'])
def get_controller_status():
    try:
        osken_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                cmdline = ' '.join(proc.info['cmdline'] or [])
                if 'osken-manager' in cmdline:
                    osken_running = True
                    break
            except Exception:
                pass

        ovs_running = False
        try:
            result = subprocess.run(['sudo', 'ovs-vsctl', 'show'],
                                  capture_output=True, text=True)
            if 'Bridge' in result.stdout:
                ovs_running = True
        except Exception:
            pass

        return jsonify({
            'success': True,
            'status': {
                'controller': 'Online' if osken_running else 'Offline',
                'ovs': 'Online' if ovs_running else 'Offline',
                'mininet': 'Online' if ovs_running else 'Offline'
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})