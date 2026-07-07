#!/usr/bin/env python3
"""
Traffic API - Lấy traffic statistics realtime
"""
from flask import Blueprint, jsonify
from services.ovs_service import OVSService

traffic_bp = Blueprint('traffic', __name__)
ovs = OVSService()

@traffic_bp.route('/api/traffic/stats', methods=['GET'])
def get_traffic_stats():
    try:
        stats = ovs.get_traffic_stats()
        
        # Lấy tổng traffic
        total_rx_rate = sum(s.get('rx_rate', 0) for s in stats.values())
        total_tx_rate = sum(s.get('tx_rate', 0) for s in stats.values())
        
        # Lấy traffic theo switch
        switch_traffic = {}
        for key, s in stats.items():
            sw = s.get('switch', 'unknown')
            if sw not in switch_traffic:
                switch_traffic[sw] = {'rx_rate': 0, 'tx_rate': 0}
            switch_traffic[sw]['rx_rate'] += s.get('rx_rate', 0)
            switch_traffic[sw]['tx_rate'] += s.get('tx_rate', 0)
        
        return jsonify({
            'success': True,
            'ports': stats,
            'switch_traffic': switch_traffic,
            'total': {
                'rx_rate': total_rx_rate,
                'tx_rate': total_tx_rate,
                'rx_rate_kb': total_rx_rate / 1024 if total_rx_rate else 0,
                'tx_rate_kb': total_tx_rate / 1024 if total_tx_rate else 0,
            }
        })
    except Exception as e:
        print(f"Error in traffic API: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'ports': {},
            'switch_traffic': {},
            'total': {'rx_rate': 0, 'tx_rate': 0, 'rx_rate_kb': 0, 'tx_rate_kb': 0}
        }), 500