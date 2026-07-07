#!/usr/bin/env python3
"""
SDN Management Dashboard - Main App
"""
from flask import Flask, render_template, jsonify
from flask_cors import CORS

from shared import add_event_log
from api.docker import docker_bp
from api.alert import alert_bp        # Thêm dòng này
from api.traffic import traffic_bp

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

# ============================================
# Register Blueprints
# ============================================
from api.dashboard import dashboard_bp
from api.flows import flows_bp
from api.ports import ports_bp
from api.hosts import hosts_bp
from api.topology import topology_bp
from api.policies import policies_bp
from api.ping import ping_bp
from api.system import system_bp
from api.controller import controller_bp

app.register_blueprint(dashboard_bp)
app.register_blueprint(flows_bp)
app.register_blueprint(ports_bp)
app.register_blueprint(hosts_bp)
app.register_blueprint(topology_bp)
app.register_blueprint(policies_bp)
app.register_blueprint(ping_bp)
app.register_blueprint(system_bp)
app.register_blueprint(controller_bp)
app.register_blueprint(docker_bp)
app.register_blueprint(alert_bp)  # Đăng ký blueprint alert_bp
app.register_blueprint(traffic_bp)


# ============================================
# Routes
# ============================================
@app.route('/')
def index():
    return render_template('index.html')

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ============================================
# Main
# ============================================
if __name__ == '__main__':
    add_event_log('System initialized', 'info')
    print("=" * 60)
    print("SDN Management Dashboard")
    print("=" * 60)
    print("Starting web server on http://localhost:5000")
    print("=" * 60)
    app.run(host='0.0.0.0', port=5000, debug=True)