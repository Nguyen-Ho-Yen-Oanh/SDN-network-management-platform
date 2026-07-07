#!/usr/bin/env python3

from mininet.net import Mininet
from mininet.node import RemoteController, OVSSwitch
from mininet.nodelib import NAT
from mininet.cli import CLI
from mininet.log import setLogLevel, info


def topology():

    net = Mininet(
        controller=RemoteController,
        switch=OVSSwitch,
        build=False
    )

    info("*** Adding controller\n")
    net.addController(
        "c0",
        controller=RemoteController,
        ip="127.0.0.1",
        port=6653
    )

    info("*** Adding switches\n")
    s1 = net.addSwitch("s1")
    s2 = net.addSwitch("s2")

    info("*** Adding hosts\n")
    
    # Tạo 6 hosts, chia đều vào 2 switches
    # h1, h2, h3 -> s1
    # h4, h5, h6 -> s2
    hosts_s1 = []
    hosts_s2 = []
    
    for i in range(1, 6):  # h1, h2, h3, h4, h5
        h = net.addHost(
            f"h{i}",
            ip=f"10.0.0.{i}/24",
            defaultRoute="via 10.0.0.254"
        )
        hosts_s1.append(h)
        info(f"  Added h{i} -> s1\n")
    
    for i in range(6, 11):  # h6, h7, h8, h9, h10
        h = net.addHost(
            f"h{i}",
            ip=f"10.0.0.{i}/24",
            defaultRoute="via 10.0.0.254"
        )
        hosts_s2.append(h)
        info(f"  Added h{i} -> s2\n")

    info("*** Adding NAT\n")
    nat = net.addHost(
        "nat0",
        cls=NAT,
        ip="10.0.0.254/24",
        inNamespace=False
    )

    info("*** Creating links\n")
    # Kết nối hosts vào switch
    for h in hosts_s1:
        net.addLink(h, s1)
    for h in hosts_s2:
        net.addLink(h, s2)
    
    # Kết nối 2 switches với nhau (trunk)
    net.addLink(s1, s2)
    
    # NAT kết nối vào s1
    net.addLink(nat, s1)

    info("*** Building network\n")
    net.build()

    info("*** Starting controllers\n")
    for c in net.controllers:
        c.start()

    info("*** Starting switches\n")
    s1.start(net.controllers)
    s2.start(net.controllers)

    info("*** Configuring NAT\n")
    nat.configDefault()

    info("*** Configure DNS\n")
    all_hosts = hosts_s1 + hosts_s2
    for h in all_hosts:
        h.cmd("rm -f /etc/resolv.conf")
        h.cmd("sh -c \"echo nameserver 8.8.8.8 > /etc/resolv.conf\"")
        h.cmd("sh -c \"echo nameserver 1.1.1.1 >> /etc/resolv.conf\"")

    info("*** Ready!\n")
    print()
    print("=" * 50)
    print(" SDN PROJECT READY")
    print("=" * 50)
    print("Topology:")
    print("  s1 ----- s2")
    print("  |        |")
    print("  h1       h6")
    print("  h2       h7")
    print("  h3       h8")
    print("  h4       h9")
    print("  h5       h10")
    print()
    print(f" Total hosts: {len(all_hosts)}")
    print(" Test commands:")
    print("  pingall")
    print("  h1 ping -c 3 h4   # ping qua 2 switches")
    print("  h1 ping -c 3 8.8.8.8")
    print("=" * 50)
    print()

    CLI(net)

    net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    topology()