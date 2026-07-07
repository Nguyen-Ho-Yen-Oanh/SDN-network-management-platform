from os_ken.base import app_manager
from os_ken.controller import ofp_event
from os_ken.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER
from os_ken.controller.handler import set_ev_cls
from os_ken.lib import hub
from os_ken.ofproto import ofproto_v1_3

from os_ken.lib.packet import packet
from os_ken.lib.packet import ethernet
from os_ken.lib.packet import ether_types

from os_ken.lib import hub
import json
import threading
from flask import Flask, request, jsonify

# Tạo Flask server riêng cho Controller API
controller_api = Flask(__name__)

# Lưu policies
blocked_macs = []
blocked_ips = []
blocked_domains = []

@controller_api.route('/api/block/mac', methods=['POST'])
def block_mac_api():
    data = request.json
    mac = data.get('mac')
    if mac and mac not in blocked_macs:
        blocked_macs.append(mac)
        return jsonify({'status': 'success', 'message': f'Blocked {mac}'})
    return jsonify({'status': 'error', 'message': 'MAC already blocked or invalid'})

@controller_api.route('/api/unblock/mac', methods=['POST'])
def unblock_mac_api():
    data = request.json
    mac = data.get('mac')
    if mac in blocked_macs:
        blocked_macs.remove(mac)
        return jsonify({'status': 'success', 'message': f'Unblocked {mac}'})
    return jsonify({'status': 'error', 'message': 'MAC not found'})

@controller_api.route('/api/policies', methods=['GET'])
def get_policies_api():
    return jsonify({
        'blocked_macs': blocked_macs,
        'blocked_ips': blocked_ips,
        'blocked_domains': blocked_domains
    })

def run_api_server():
    controller_api.run(host='0.0.0.0', port=8080)

class SimpleSwitch13(app_manager.OSKenApp):

    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(SimpleSwitch13, self).__init__(*args, **kwargs)
        self.mac_to_port = {}
        self.datapaths = {}
        self.acl_rules = []  # Sẽ được cập nhật từ API
    
        # Start API server trong thread riêng
        threading.Thread(target=run_api_server, daemon=True).start()
    
        # Start monitor thread
        self.monitor_thread = hub.spawn(self._monitor)

    def sync_acl_rules(self):
        """Đồng bộ ACL rules từ blocked_macs"""
        self.acl_rules = [(mac, '*') for mac in blocked_macs]  # Block từ MAC đến mọi đích

    def add_flow(self, datapath, priority, match, actions, idle_timeout=0, hard_timeout=0):
        """
        Add a flow entry to the switch's flow table
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        inst = [
            parser.OFPInstructionActions(
                ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst,
            idle_timeout=idle_timeout,
            hard_timeout=hard_timeout
        )

        datapath.send_msg(mod)

    def _monitor(self):
        """
        Monitor thread that periodically requests flow and port statistics
        Every 10 seconds, ask all switches for their statistics
        """
        while True:
            hub.sleep(10)
            for dp in self.datapaths.values():
                self._request_stats(dp)

    def _request_stats(self, datapath):
        """
        Send flow statistics and port statistics request to a specific switch
        """
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Request flow statistics
        req_flow = parser.OFPFlowStatsRequest(datapath)
        datapath.send_msg(req_flow)

        # Request port statistics
        req_port = parser.OFPPortStatsRequest(
            datapath,
            0,
            ofproto.OFPP_ANY
        )
        datapath.send_msg(req_port)

    @set_ev_cls(ofp_event.EventOFPFlowStatsReply, MAIN_DISPATCHER)
    def _flow_stats_reply_handler(self, ev):
        """
        Handle flow statistics reply from switch
        Print flow statistics in a formatted way
        """
        body = ev.msg.body
        datapath = ev.msg.datapath
        dpid = datapath.id

        if not body:
            return

        # Clear terminal and print header
        print("\033[2J\033[H")
        print("=" * 60)
        print("FLOW STATISTICS REPORT")
        print("=" * 60)
        print(f"Switch ID: {dpid}")
        print("-" * 60)

        flow_count = 0
        for stat in body:
            # Skip table-miss flow (priority 0)
            if stat.priority == 0:
                continue

            # Get flow match information
            match = stat.match
            in_port = match.get('in_port', 'N/A')
            eth_src = match.get('eth_src', 'N/A')
            eth_dst = match.get('eth_dst', 'N/A')

            # Get statistics
            packet_count = stat.packet_count
            byte_count = stat.byte_count
            duration_sec = stat.duration_sec

            if packet_count > 0:
                flow_count += 1
                print(f"\nFlow {flow_count}:")
                print(f"  In Port  : {in_port}")
                print(f"  Src MAC  : {eth_src}")
                print(f"  Dst MAC  : {eth_dst}")
                print(f"  Packets  : {packet_count}")
                print(f"  Bytes    : {byte_count}")
                print(f"  Duration : {duration_sec} sec")

        if flow_count == 0:
            print("\nNo active flows with traffic yet.")

        print("-" * 60)
        print(f"Total flows shown: {flow_count}")
        print("=" * 60)

    @set_ev_cls(ofp_event.EventOFPPortStatsReply, MAIN_DISPATCHER)
    def port_stats_reply_handler(self, ev):
        """
        Handle port statistics reply from switch
        Print port statistics
        """
        body = ev.msg.body
        datapath = ev.msg.datapath
        dpid = datapath.id

        if not body:
            return

        print("\n" + "=" * 60)
        print(f"PORT STATISTICS - Switch {dpid}")
        print("=" * 60)

        for stat in body:
            # Skip internal ports (port number > 100)
            if stat.port_no < 100:
                print(f"\nPort {stat.port_no}:")
                print(f"  RX Packets: {stat.rx_packets}")
                print(f"  TX Packets: {stat.tx_packets}")
                print(f"  RX Bytes  : {stat.rx_bytes}")
                print(f"  TX Bytes  : {stat.tx_bytes}")
                print(f"  RX Errors : {stat.rx_errors}")
                print(f"  TX Errors : {stat.tx_errors}")

        print("=" * 60)

    @set_ev_cls(ofp_event.EventOFPStateChange, [MAIN_DISPATCHER, CONFIG_DISPATCHER])
    def state_change_handler(self, ev):
        """
        Handle switch connection/disconnection events
        Register datapath when connected, remove when disconnected
        """
        datapath = ev.datapath
        dpid = datapath.id

        if ev.state == MAIN_DISPATCHER:
            # Switch connected
            self.datapaths[dpid] = datapath
            self.logger.info(f"Switch {dpid} connected and registered")

        elif ev.state == CONFIG_DISPATCHER:
            # Switch disconnected
            if dpid in self.datapaths:
                del self.datapaths[dpid]
                self.logger.info(f"Switch {dpid} disconnected and unregistered")

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """
        Handle switch features response
        Install default table-miss flow entry
        """
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Install table-miss flow entry
        match = parser.OFPMatch()

        actions = [
            parser.OFPActionOutput(
                ofproto.OFPP_CONTROLLER,
                ofproto.OFPCML_NO_BUFFER
            )
        ]

        self.add_flow(datapath, 0, match, actions)

        self.logger.info(f"Switch {datapath.id} connected and table-miss installed!")

    def _is_multicast_mac(self, mac):
        """
        Check if MAC address is multicast/broadcast
        """
        # Multicast MAC: first byte ends with 1 (bit 0 of first byte)
        # Example: 01:00:5e, 33:33:00
        first_byte = mac.split(':')[0]
        if int(first_byte, 16) & 1:
            return True
        return False

    def check_acl(self, src, dst):
        """Return True nếu packet bị chặn"""
        # Kiểm tra MAC bị block
        if src in blocked_macs:
            return True
        return False

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        """
        Handle packet-in events from the switch
        Learn MAC addresses and install flows
        """
        msg = ev.msg
        datapath = msg.datapath
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        in_port = msg.match["in_port"]

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)

        if not eth:
            return

        # Ignore LLDP packets
        if eth.ethertype == ether_types.ETH_TYPE_LLDP:
            return

        # Ignore IPv6 packets
        if eth.ethertype == ether_types.ETH_TYPE_IPV6:
            return

        dst = eth.dst
        src = eth.src
        dpid = datapath.id

        # Ignore multicast/broadcast source MAC
        if self._is_multicast_mac(src):
            return

        # ===========================
        # ACL Check - DROP if blocked
        # ===========================
        if self.check_acl(src, dst):
            self.logger.info(f"ACL DROP: {src} -> {dst}")

            # Install DROP flow with high priority
            match = parser.OFPMatch(
                in_port=in_port,
                eth_src=src,
                eth_dst=dst
            )

            self.add_flow(
                datapath,
                priority=100,
                match=match,
                actions=[],  # Empty actions = DROP
                idle_timeout=60
            )

            return  # Stop processing, packet is dropped

        # ===========================
        # Learning Switch (giữ nguyên)
        # ===========================

        # Initialize MAC to port table for this switch if not exists
        self.mac_to_port.setdefault(dpid, {})

        # Learn MAC source address (only for unicast)
        if not self._is_multicast_mac(src):
            self.mac_to_port[dpid][src] = in_port

        # Determine output port
        if dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][dst]
        elif self._is_multicast_mac(dst):
            # For multicast/broadcast, flood
            out_port = ofproto.OFPP_FLOOD
        else:
            # Unknown unicast, flood
            out_port = ofproto.OFPP_FLOOD

        actions = [
            parser.OFPActionOutput(out_port)
        ]

        # Install flow if destination MAC is known and not multicast
        if out_port != ofproto.OFPP_FLOOD and not self._is_multicast_mac(dst):
            match = parser.OFPMatch(
                in_port=in_port,
                eth_src=src,
                eth_dst=dst
            )

            self.add_flow(
                datapath,
                1,
                match,
                actions,
                idle_timeout=300  # Auto remove after 300 seconds idle
            )

            self.logger.info(
                f"Flow installed: {src} -> {dst} via port {out_port}"
            )

        # Construct and send packet-out
        data = None
        if msg.buffer_id == ofproto.OFP_NO_BUFFER:
            data = msg.data

        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=data
        )

        datapath.send_msg(out)
