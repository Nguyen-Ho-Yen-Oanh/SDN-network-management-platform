#!/usr/bin/env python3
"""
Docker Service - Quản lý container
"""
import subprocess
import re
import json

class DockerService:
    def __init__(self):
        self.containers = []

    def get_containers(self):
        """Lấy danh sách tất cả container"""
        try:
            result = subprocess.run(
                ['docker', 'ps', '-a', '--format', 'json'],
                capture_output=True, text=True
            )
            containers = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        data = json.loads(line)
                        containers.append({
                            'id': data.get('ID', '')[:12],
                            'name': data.get('Names', ''),
                            'image': data.get('Image', ''),
                            'status': data.get('State', ''),
                            'created': data.get('CreatedAt', ''),
                            'running': data.get('State') == 'running'
                        })
                    except:
                        pass
            return containers
        except Exception as e:
            print(f"Error getting containers: {e}")
            return []

    def get_container_stats(self, container_id):
        """Lấy stats của container"""
        try:
            result = subprocess.run(
                ['docker', 'stats', '--no-stream', '--format', 'json', container_id],
                capture_output=True, text=True
            )
            if result.stdout:
                data = json.loads(result.stdout)
                return {
                    'cpu': float(data.get('CPUPerc', '0%').replace('%', '')),
                    'mem': data.get('MemUsage', '0B / 0B'),
                    'mem_percent': float(data.get('MemPerc', '0%').replace('%', '')),
                    'net_io': data.get('NetIO', '0B / 0B'),
                    'block_io': data.get('BlockIO', '0B / 0B')
                }
        except:
            pass
        return None

    def start_container(self, container_id):
        """Start container"""
        try:
            subprocess.run(['docker', 'start', container_id], check=True)
            return {'success': True, 'message': f'Started {container_id}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def stop_container(self, container_id):
        """Stop container"""
        try:
            subprocess.run(['docker', 'stop', container_id], check=True)
            return {'success': True, 'message': f'Stopped {container_id}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def restart_container(self, container_id):
        """Restart container"""
        try:
            subprocess.run(['docker', 'restart', container_id], check=True)
            return {'success': True, 'message': f'Restarted {container_id}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_docker_info(self):
        """Lấy thông tin Docker system"""
        try:
            result = subprocess.run(
                ['docker', 'info', '--format', 'json'],
                capture_output=True, text=True
            )
            if result.stdout:
                data = json.loads(result.stdout)
                return {
                    'containers': data.get('Containers', 0),
                    'running': data.get('ContainersRunning', 0),
                    'stopped': data.get('ContainersStopped', 0),
                    'images': data.get('Images', 0),
                    'version': data.get('ServerVersion', 'N/A')
                }
        except:
            pass
        return {'containers': 0, 'running': 0, 'stopped': 0, 'images': 0, 'version': 'N/A'}
