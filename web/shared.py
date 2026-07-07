#!/usr/bin/env python3
"""
Shared variables and functions for all modules
"""
from datetime import datetime

# ============================================
# Event Log
# ============================================
event_logs = []
MAX_LOGS = 100

def add_event_log(message, level='info'):
    event_logs.append({
        'time': datetime.now().strftime('%H:%M:%S'),
        'message': message,
        'level': level
    })
    if len(event_logs) > MAX_LOGS:
        event_logs.pop(0)

# ============================================
# Policies
# ============================================
policies = {
    'blocked_macs': [],
    'blocked_ips': [],
    'blocked_domains': []
}