from flask import Blueprint, jsonify, request
from services.docker_service import DockerService
from shared import add_event_log

docker_bp = Blueprint('docker', __name__)
docker_service = DockerService()

@docker_bp.route('/api/docker/containers', methods=['GET'])
def get_containers():
    containers = docker_service.get_containers()
    stats = docker_service.get_docker_info()
    return jsonify({
        'success': True,
        'containers': containers,
        'stats': stats
    })

@docker_bp.route('/api/docker/container/<container_id>/start', methods=['POST'])
def start_container(container_id):
    result = docker_service.start_container(container_id)
    if result['success']:
        add_event_log(f'Docker: Started container {container_id}', 'info')
    return jsonify(result)

@docker_bp.route('/api/docker/container/<container_id>/stop', methods=['POST'])
def stop_container(container_id):
    result = docker_service.stop_container(container_id)
    if result['success']:
        add_event_log(f'Docker: Stopped container {container_id}', 'warning')
    return jsonify(result)

@docker_bp.route('/api/docker/container/<container_id>/restart', methods=['POST'])
def restart_container(container_id):
    result = docker_service.restart_container(container_id)
    if result['success']:
        add_event_log(f'Docker: Restarted container {container_id}', 'info')
    return jsonify(result)

@docker_bp.route('/api/docker/container/<container_id>/stats', methods=['GET'])
def get_container_stats(container_id):
    stats = docker_service.get_container_stats(container_id)
    return jsonify({
        'success': True,
        'stats': stats
    })
