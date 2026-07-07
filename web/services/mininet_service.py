# #!/usr/bin/env python3
# """
# Mininet Service - Giao tiếp với Mininet
# """
# import subprocess
# import re
# import json

# class MininetService:
#     def __init__(self):
#         self.hosts = []
#         self.switches = []
#         self.links = []
#         self._discover_topology()

#     def _discover_topology(self):
#         """Phát hiện topology từ Mininet"""
#         try:
#             # Lấy danh sách hosts
#             result = subprocess.run(['sudo', 'mn', '-c'], capture_output=True, text=True)
#             # Thực tế cần lấy từ OVS
#             self._get_ovs_info()
#         except Exception as e:
#             print(f"Error discovering topology: {e}")

#     def _get_ovs_info(self):
#         """Lấy thông tin từ OVS"""
#         try:
#             # Lấy bridges
#             result = subprocess.run(['sudo', 'ovs-vsctl', 'list-br'], 
#                                   capture_output=True, text=True)
#             bridges = result.stdout.strip().split('\n')
            
#             for bridge in bridges:
#                 if bridge:
#                     self.switches.append({'id': bridge, 'type': 'switch'})
                    
#                     # Lấy ports
#                     result = subprocess.run(['sudo', 'ovs-vsctl', 'list-ports', bridge],
#                                           capture_output=True, text=True)
#                     ports = result.stdout.strip().split('\n')
                    
#                     for port in ports:
#                         if port and 'eth' in port:
#                             # Đây là host
#                             host_id = port.replace('s1-', '').replace('eth', 'h')
#                             self.hosts.append({
#                                 'id': host_id,
#                                 'ip': f'10.0.0.{host_id.replace("h", "")}',
#                                 'mac': f'00:00:00:00:00:0{host_id.replace("h", "")}',
#                                 'status': 'online'
#                             })
#         except Exception as e:
#             print(f"Error getting OVS info: {e}")

#     def get_hosts(self):
#         """Lấy danh sách hosts"""
#         return self.hosts

#     def get_switches(self):
#         """Lấy danh sách switches"""
#         return self.switches

#     def get_topology(self):
#         """Lấy topology"""
#         return {
#             'nodes': self.switches + self.hosts,
#             'links': [
#                 {'source': host['id'], 'target': self.switches[0]['id'] if self.switches else 's1'}
#                 for host in self.hosts
#             ]
#         }

#     def ping(self, src, dst):
#         """Ping từ host này đến host khác"""
#         try:
#             cmd = f'sudo mn --test pingpair --controller remote'
#             result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
#             return {
#                 'success': True,
#                 'output': result.stdout,
#                 'src': src,
#                 'dst': dst
#             }
#         except Exception as e:
#             return {'success': False, 'error': str(e)}

#     def ping_internet(self, host, target='8.8.8.8'):
#         """Ping ra Internet từ host"""
#         try:
#             cmd = f'sudo mn --test pingpair --controller remote'
#             result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
#             return {
#                 'success': True,
#                 'output': result.stdout,
#                 'host': host,
#                 'target': target
#             }
#         except Exception as e:
#             return {'success': False, 'error': str(e)}