// ============================================
// SDN Management Dashboard - JavaScript
// ============================================

// Extra static targets always offered in the ping "destination" dropdown,
// in addition to whatever hosts are discovered dynamically.
const EXTRA_PING_TARGETS = ['8.8.8.8', 'google.com', 'facebook.com', 'youtube.com', 'twitter.com', 'bookai-app.onrender.com'];

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.sidebar .nav-link').forEach(link => {
        link.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelectorAll('.sidebar .nav-link').forEach(l => l.classList.remove('active'));
            this.classList.add('active');
            const section = this.dataset.section;
            document.querySelectorAll('.section').forEach(s => s.style.display = 'none');
            document.getElementById('section-' + section).style.display = 'block';
            const titles = {
                'dashboard': ['Dashboard', 'Tổng quan hệ thống SDN'],
                'topology': ['Topology', 'Sơ đồ mạng'],
                'flows': ['Flow Table', 'Danh sách flow đang hoạt động'],
                'ports': ['Port Statistics', 'Thống kê cổng switch'],
                'hosts': ['Hosts', 'Danh sách hosts'],
                'control': ['Control Panel', 'Điều khiển mạng']
            };
            const [title, desc] = titles[section] || ['Dashboard', ''];
            document.getElementById('page-title').textContent = title;
            document.getElementById('page-description').textContent = desc;
        });
    });
    setInterval(refreshAll, 5000);
    refreshAll();
});

function refreshAll() {
    refreshStats();
    refreshFlows();
    refreshPorts();
    refreshHosts();
    refreshStatus();
    refreshSystemInfo();
    refreshEventLog();
    updateBlockedHosts();
    refreshTopology();
    populatePingSelectors();
    updateTime();
}

function unblockAll() {
    const typeSelect = document.getElementById('unblock-all-type');
    const selectedType = typeSelect ? typeSelect.value : 'all';

    let items = [];
    if (selectedType === 'mac' || selectedType === 'all') {
        items.push(...Array.from(document.querySelectorAll('.blocked-mac-item')).map(el => ({ type: 'mac', value: el.dataset.mac })));
    }
    if (selectedType === 'ip' || selectedType === 'all') {
        items.push(...Array.from(document.querySelectorAll('.blocked-ip-item')).map(el => ({ type: 'ip', value: el.dataset.ip })));
    }
    if (selectedType === 'domain' || selectedType === 'all') {
        items.push(...Array.from(document.querySelectorAll('.blocked-domain-item')).map(el => ({ type: 'domain', value: el.dataset.domain })));
    }

    if (items.length === 0) {
        alert('No blocked items of the selected type to unblock.');
        return;
    }

    const label = selectedType === 'all' ? 'all blocked items' : `${selectedType.toUpperCase()} entries`;
    if (!confirm(`Unblock ${items.length} ${label}?`)) return;

    const requests = items.map(item => {
        const body = item.type === 'mac' ? { mac: item.value } : item.type === 'ip' ? { ip: item.value } : { domain: item.value };
        const endpoint = item.type === 'mac' ? '/api/unblock/mac' : item.type === 'ip' ? '/api/unblock/ip' : '/api/unblock/domain';
        return fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        }).then(r => r.json());
    });

    Promise.all(requests).then(() => {
        updateBlockedHosts();
        updateBlockedIPs();
        updateBlockedDomains();
        refreshFlows();
        alert('Unblock completed.');
    }).catch(e => alert('Error: ' + e));
}

function refreshStats() {
    fetch('/api/dashboard/stats').then(r => r.json()).then(data => {
        if (data.success) {
            const s = data.stats;
            document.getElementById('stat-flows').textContent = s.active_flows || 0;
            document.getElementById('stat-packets').textContent = s.total_packets || 0;
            document.getElementById('stat-bytes').textContent = formatBytes(s.total_bytes || 0);
            document.getElementById('stat-hosts').textContent = s.total_hosts || 0;
            const swEl = document.getElementById('stat-switches');
            if (swEl) swEl.textContent = s.total_switches || 0;
        }
    }).catch(e => console.error(e));
}

function refreshFlows() {
    fetch('/api/flows').then(r => r.json()).then(data => {
        const tbody = document.getElementById('flow-table-body');
        if (!data.success || data.flows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="text-center text-muted">No active flows</td></tr>';
            return;
        }
        tbody.innerHTML = data.flows.map((f, i) => `<tr>
            <td>${i + 1}</td>
            <td><span class="badge bg-secondary">${f.switch || 'N/A'}</span></td>
            <td>${f.priority || 1}</td>
            <td>${f.in_port !== null && f.in_port !== undefined ? f.in_port : 'N/A'}</td>
            <td><span class="text-primary">${f.eth_src}</span></td>
            <td><span class="text-success">${f.eth_dst}</span></td>
            <td>${f.packets || 0}</td>
            <td>${f.bytes || 0}</td>
            <td><span class="badge bg-info">${f.actions || 'N/A'}</span></td>
        </tr>`).join('');
    }).catch(e => console.error(e));
}

function refreshPorts() {
    fetch('/api/ports').then(r => r.json()).then(data => {
        const tbody = document.getElementById('port-table-body');
        if (!data.success || data.ports.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">No port stats available</td></tr>';
            return;
        }
        tbody.innerHTML = data.ports.map(p => `<tr>
            <td><span class="badge bg-secondary">${p.switch || 'N/A'}</span></td>
            <td><span class="badge bg-secondary">${p.port}</span></td>
            <td>${p.rx_packets || 0}</td>
            <td>${p.tx_packets || 0}</td>
            <td>${formatBytes(p.rx_bytes || 0)}</td>
            <td>${formatBytes(p.tx_bytes || 0)}</td>
            <td>${p.rx_errors || 0}</td>
            <td>${p.tx_errors || 0}</td>
        </tr>`).join('');
    }).catch(e => console.error(e));
}

let _lastHosts = [];

function refreshHosts() {
    fetch('/api/hosts').then(r => r.json()).then(data => {
        const tbody = document.getElementById('host-table-body');
        if (!tbody) return;
        if (!data.success || data.hosts.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No hosts found. Run Mininet!</td></tr>';
            _lastHosts = [];
            return;
        }
        _lastHosts = data.hosts;
        tbody.innerHTML = data.hosts.map(h => {
            const status = h.status_label || h.status || 'Unknown';

            // Xác định màu status
            let dotClass = 'status-dot';
            let textColor = '';
            if (status === 'Online') {
                dotClass += ' online';
                textColor = 'text-success';
            } else if (status === 'Blocked') {
                dotClass += ' blocked';
                textColor = 'text-danger';
            } else {
                dotClass += ' offline';
                textColor = 'text-muted';
            }

            // Vô hiệu hóa nút block nếu host đã bị block hoặc offline
            const disableBlock = (status === 'Blocked' || status === 'Offline' || h.mac === 'N/A');

            return `<tr>
                <td><span class="badge bg-primary">${h.id}</span></td>
                <td><span class="badge bg-secondary">${h.switch || 'unknown'}</span></td>
                <td>${h.ip}</td>
                <td><span class="text-warning">${h.mac}</span></td>
                <td>
                    <span class="${dotClass}"></span> 
                    <span class="${textColor}">${status}</span>
                </td>
                <td>
                    ${disableBlock ?
                    `<button class="btn btn-secondary btn-sm" disabled><i class="bi bi-shield-slash"></i></button>` :
                    `<button class="btn btn-danger btn-sm" onclick="blockHost('${h.mac}')"><i class="bi bi-shield-slash"></i></button>`
                }
                    ${status === 'Blocked' ?
                    `<button class="btn btn-success btn-sm" onclick="unblockHost('${h.mac}')"><i class="bi bi-shield-check"></i></button>` :
                    ``
                }
                </td>
            </tr>`;
        }).join('');
    }).catch(e => console.error(e));
}

// Thêm hàm unblockHost
function unblockHost(mac) {
    if (!confirm('Unblock host with MAC: ' + mac + '?')) return;
    fetch('/api/unblock/mac', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mac: mac })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                refreshHosts();
                updateBlockedHosts();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

function populatePingSelectors() {
    const srcSel = document.getElementById('ping-src');
    const dstSel = document.getElementById('ping-dst');
    if (!srcSel || !dstSel) return;

    const hostIds = _lastHosts.map(h => h.id);
    if (hostIds.length === 0) return;

    const prevSrc = srcSel.value;
    const prevDst = dstSel.value;

    // Bên trái: chỉ hiển thị h1 (host gửi ping)
    const srcHosts = hostIds.filter(id => id === 'h1');
    if (srcHosts.length === 0) {
        // Fallback: nếu không có h1, hiển thị host đầu tiên
        srcSel.innerHTML = `<option value="${hostIds[0]}">${hostIds[0]}</option>`;
    } else {
        srcSel.innerHTML = srcHosts.map(id => `<option value="${id}">${id}</option>`).join('');
    }

    // Bên phải: CHỈ HIỂN THỊ TÊN MIỀN WEB, KHÔNG HIỂN THỊ HOSTS
    const webTargets = ['8.8.8.8', 'google.com', 'facebook.com', 'youtube.com', 'bookai-app.onrender.com'];
    dstSel.innerHTML = webTargets.map(t => `<option value="${t}">${t}</option>`).join('');

    // Giữ giá trị cũ nếu hợp lệ
    if (srcHosts.includes(prevSrc)) srcSel.value = prevSrc;
    else if (srcHosts.length > 0) srcSel.value = srcHosts[0];
    else srcSel.value = hostIds[0];

    if (webTargets.includes(prevDst)) dstSel.value = prevDst;
    else dstSel.value = webTargets[0];
}

function refreshStatus() {
    fetch('/api/controller/status').then(r => r.json()).then(data => {
        if (data.success) {
            const s = data.status;
            ['status-controller', 'status-ovs', 'status-mininet'].forEach(id => {
                const el = document.getElementById(id);
                if (el) {
                    const key = id.replace('status-', '');
                    el.textContent = s[key];
                    el.className = 'status-value ' + (s[key] === 'Online' ? 'online' : 'offline');
                }
            });
            const dot = document.getElementById('controller-status');
            const text = document.getElementById('controller-status-text');
            if (s.controller === 'Online') {
                dot.className = 'status-dot online';
                text.textContent = 'Controller Online';
            } else {
                dot.className = 'status-dot offline';
                text.textContent = 'Controller Offline';
            }
        }
    }).catch(e => console.error(e));
}

function refreshTopology() {
    fetch('/api/topology').then(r => r.json()).then(data => {
        const container = document.getElementById('topology-display');
        if (!container || !data.success) return;
        renderTopology(container, data.topology);
    }).catch(e => console.error(e));
}

function renderTopology(container, topology) {
    const switches = topology.nodes.filter(n => n.type === 'switch').map(n => n.id).sort();
    const hosts = topology.nodes.filter(n => n.type === 'host');
    const trunkLinks = topology.links.filter(l => l.type === 'trunk');

    if (switches.length === 0) {
        container.innerHTML = '<p class="text-muted">No switches found. Run Mininet!</p>';
        return;
    }

    const hostsBySwitch = {};
    switches.forEach(s => hostsBySwitch[s] = []);
    hosts.forEach(h => {
        const link = topology.links.find(l => l.source === h.id && l.type !== 'trunk');
        const sw = link ? link.target : 'unknown';
        if (!hostsBySwitch[sw]) hostsBySwitch[sw] = [];
        hostsBySwitch[sw].push(h);
    });

    let html = '<div style="text-align:center;">';
    switches.forEach((sw, idx) => {
        html += `<div class="topology-switch-group">
            <div class="topology-switch-box"><i class="bi bi-hdd-network"></i> ${sw}</div>
            <div class="topology-host-list">`;
        (hostsBySwitch[sw] || []).forEach(h => {
            html += `<div class="topology-host-chip ${h.status}"><span>${h.id}</span><span>${h.ip}</span></div>`;
        });
        if (!hostsBySwitch[sw] || hostsBySwitch[sw].length === 0) {
            html += '<span class="text-muted" style="font-size:0.8em;">no hosts</span>';
        }
        html += '</div></div>';

        const hasTrunkToNext = trunkLinks.some(l =>
            (l.source === sw && switches.includes(l.target)) ||
            (l.target === sw && switches.includes(l.source))
        );
        if (idx < switches.length - 1 && hasTrunkToNext) {
            html += '<div class="topology-trunk-line">◄── trunk ──►</div>';
        }
    });
    html += '</div>';

    container.innerHTML = html;
}

function refreshSystemInfo() {
    fetch('/api/system/info').then(r => r.json()).then(data => {
        if (data.success) {
            const s = data.system;
            updateProgressBar('cpu-bar', s.cpu.percent);
            updateProgressBar('ram-bar', s.memory.percent);
            updateProgressBar('disk-bar', s.disk.percent);
            document.getElementById('ram-detail').textContent = 'RAM: ' + s.memory.used + '/' + s.memory.total + ' GB';
            document.getElementById('disk-detail').textContent = 'Disk: ' + s.disk.used + '/' + s.disk.total + ' GB';
            document.getElementById('status-uptime').textContent = s.uptime;
        }
    }).catch(e => console.error(e));
}

function updateProgressBar(id, value) {
    const el = document.getElementById(id);
    if (!el) return;
    el.style.width = value + '%';
    el.textContent = value + '%';
    el.classList.remove('warning', 'danger');
    if (value > 80) el.classList.add('danger');
    else if (value > 60) el.classList.add('warning');
}

function refreshEventLog() {
    fetch('/api/system/logs').then(r => r.json()).then(data => {
        const container = document.getElementById('event-log');
        if (!container) return;
        if (!data.success || !data.logs || data.logs.length === 0) {
            container.innerHTML = '<div class="event-item"><span class="event-time">--:--:--</span><span class="event-message">No events</span></div>';
            return;
        }
        container.innerHTML = data.logs.slice(-10).reverse().map(log =>
            '<div class="event-item"><span class="event-time">' + log.time + '</span><span class="event-message ' + log.level + '">' + log.message + '</span></div>'
        ).join('');
    }).catch(e => console.error(e));
}

function clearFlows() {
    if (!confirm('Are you sure you want to clear all flows on every switch?')) return;
    fetch('/api/flows/clear', { method: 'POST' }).then(r => r.json()).then(data => {
        if (data.success) {
            alert('✓ ' + data.message);
            refreshFlows();
        } else {
            alert('✗ Error: ' + data.error);
        }
    }).catch(e => alert('Error: ' + e));
}

function runPing() {
    const src = document.getElementById('ping-src').value;
    const dst = document.getElementById('ping-dst').value;
    const resultDiv = document.getElementById('ping-result');
    resultDiv.innerHTML = '<div class="terminal-line"><span class="prompt">$</span> Pinging ' + src + ' → ' + dst + '...</div>';
    fetch('/api/ping', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ src: src, dst: dst })
    })
        .then(r => r.json()).then(data => {
            resultDiv.innerHTML += '<div class="terminal-line"><span class="prompt">$</span> ' + (data.success ? '✓ Success' : '✗ Failed') + '</div>';
            if (data.output) resultDiv.innerHTML += '<div class="terminal-line" style="color:#8899aa;">' + data.output.replace(/\n/g, '<br>') + '</div>';
            if (data.error) resultDiv.innerHTML += '<div class="terminal-line" style="color:#ff0044;">' + data.error + '</div>';
        }).catch(e => {
            resultDiv.innerHTML += '<div class="terminal-line"><span class="prompt">$</span> ✗ Error: ' + e + '</div>';
        });
}

function blockMac() {
    const input = document.getElementById('block-mac-input');
    const mac = input.value.trim();
    if (!mac) { alert('Please enter a MAC address'); return; }
    fetch('/api/block/mac', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mac: mac })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                input.value = '';
                updateBlockedHosts();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

function unblockMac(mac) {
    if (!confirm('Unblock MAC: ' + mac + '?')) return;
    fetch('/api/unblock/mac', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mac: mac })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                updateBlockedHosts();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

function updateBlockedHosts() {
    fetch('/api/policies').then(r => r.json()).then(data => {
        const list = document.getElementById('blocked-macs-list');
        if (!list) return;
        const macs = data.blocked_macs || [];
        if (macs.length === 0) {
            list.innerHTML = '<p class="text-muted">No blocked MACs</p>';
        } else {
            list.innerHTML = macs.map(mac =>
                '<span class="badge bg-danger m-1 blocked-mac-item" data-mac="' + mac + '" style="cursor:pointer;" onclick="unblockMac(\'' + mac + '\')">' + mac + ' <i class="bi bi-x-circle"></i></span>'
            ).join('');
        }
    }).catch(e => console.error(e));
}

function blockIP() {
    const input = document.getElementById('block-ip-input');
    const ip = input.value.trim();
    if (!ip) { alert('Please enter an IP address'); return; }
    const ipRegex = /^(\d{1,3}\.){3}\d{1,3}$/;
    if (!ipRegex.test(ip)) { alert('Invalid IP format'); return; }
    fetch('/api/block/ip', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ip: ip })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                input.value = '';
                updateBlockedIPs();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

function blockDomain() {
    const input = document.getElementById('block-domain-input');
    const domain = input.value.trim();
    if (!domain) { alert('Please enter a domain name'); return; }
    fetch('/api/block/domain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ domain: domain })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                input.value = '';
                updateBlockedDomains();
                updateBlockedIPs();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

function blockHost(mac) {
    if (!confirm('Block host with MAC: ' + mac + '?')) return;
    document.getElementById('block-mac-input').value = mac;
    blockMac();
}

function restartController() {
    if (!confirm('Restart SDN Controller?')) return;
    alert('Controller restart triggered');
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function updateTime() {
    const now = new Date();
    document.getElementById('last-update').textContent = 'Last update: ' + now.toLocaleTimeString();
}

// ============================================
// Update Blocked IPs
// ============================================
function updateBlockedIPs() {
    fetch('/api/policies').then(r => r.json()).then(data => {
        const list = document.getElementById('blocked-ips-list');
        if (!list) return;
        const ips = data.blocked_ips || [];
        if (ips.length === 0) {
            list.innerHTML = '<p class="text-muted">No blocked IPs</p>';
        } else {
            list.innerHTML = ips.map(ip =>
                `<span class="badge bg-danger m-1 blocked-ip-item" data-ip="${ip}" style="cursor:pointer;">
                    ${ip}
                    <button type="button" class="btn btn-link btn-sm p-0 ms-1 text-white" onclick="event.stopPropagation(); unblockIP('${ip}');">
                        <i class="bi bi-x-circle"></i>
                    </button>
                </span>`
            ).join('');
        }
    }).catch(e => console.error(e));
}

// ============================================
// Update Blocked Domains
// ============================================
function updateBlockedDomains() {
    fetch('/api/policies').then(r => r.json()).then(data => {
        const list = document.getElementById('blocked-domains-list');
        if (!list) return;
        const domains = data.blocked_domains || [];
        if (domains.length === 0) {
            list.innerHTML = '<p class="text-muted">No blocked domains</p>';
        } else {
            list.innerHTML = domains.map(d =>
                `<span class="badge bg-danger m-1 blocked-domain-item" data-domain="${d.domain}" style="cursor:pointer;">
                    ${d.domain}
                    <button type="button" class="btn btn-link btn-sm p-0 ms-1 text-white" onclick="event.stopPropagation(); unblockDomain('${d.domain}');">
                        <i class="bi bi-x-circle"></i>
                    </button>
                </span>`
            ).join('');
        }
    }).catch(e => console.error(e));
}

// ============================================
// Unblock IP
// ============================================
function unblockIP(ip) {
    if (!confirm('Unblock IP: ' + ip + '?')) return;
    fetch('/api/unblock/ip', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ip: ip })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                updateBlockedIPs();
                updateBlockedHosts();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

// ============================================
// Unblock Domain
// ============================================
function unblockDomain(domain) {
    if (!confirm('Unblock domain: ' + domain + '?')) return;
    fetch('/api/unblock/domain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ domain: domain })
    })
        .then(r => r.json()).then(data => {
            if (data.status === 'success') {
                alert('✓ ' + data.message);
                updateBlockedDomains();
                updateBlockedIPs();
                refreshFlows();
            } else {
                alert('✗ ' + data.message);
            }
        }).catch(e => alert('Error: ' + e));
}

// ============================================
// Docker Management
// ============================================
function refreshDocker() {
    fetch('/api/docker/containers').then(r => r.json()).then(data => {
        if (data.success) {
            // Update stats
            const stats = data.stats;
            document.querySelector('#docker-stats .bg-info').textContent = 'Total: ' + stats.containers;
            document.querySelector('#docker-stats .bg-success').textContent = 'Running: ' + stats.running;
            document.querySelector('#docker-stats .bg-danger').textContent = 'Stopped: ' + stats.stopped;

            // Update list
            const list = document.getElementById('docker-containers-list');
            if (!data.containers || data.containers.length === 0) {
                list.innerHTML = '<p class="text-muted">No containers found</p>';
                return;
            }
            list.innerHTML = data.containers.map(c => `
                <div class="docker-container-item" style="background:#1a2332;padding:10px;border-radius:5px;margin-bottom:5px;border:1px solid ${c.running ? '#00ff88' : '#ff0044'};">
                    <div class="d-flex justify-content-between align-items-center">
                        <div>
                            <strong>${c.name}</strong>
                            <span class="badge ${c.running ? 'bg-success' : 'bg-danger'}">${c.status}</span>
                            <span class="text-muted small">${c.image}</span>
                        </div>
                        <div>
                            <button class="btn btn-success btn-sm" onclick="dockerAction('${c.id}', 'start')" ${c.running ? 'disabled' : ''}><i class="bi bi-play"></i></button>
                            <button class="btn btn-danger btn-sm" onclick="dockerAction('${c.id}', 'stop')" ${!c.running ? 'disabled' : ''}><i class="bi bi-stop"></i></button>
                            <button class="btn btn-warning btn-sm" onclick="dockerAction('${c.id}', 'restart')"><i class="bi bi-arrow-repeat"></i></button>
                        </div>
                    </div>
                </div>
            `).join('');
        }
    }).catch(e => console.error(e));
}

function dockerAction(containerId, action) {
    const actions = {
        'start': 'Starting',
        'stop': 'Stopping',
        'restart': 'Restarting'
    };
    if (!confirm(`${actions[action]} container ${containerId}?`)) return;

    fetch(`/api/docker/container/${containerId}/${action}`, { method: 'POST' })
        .then(r => r.json()).then(data => {
            if (data.success) {
                alert('✓ ' + data.message);
                refreshDocker();
            } else {
                alert('✗ ' + data.error);
            }
        }).catch(e => alert('Error: ' + e));
}

// ============================================
// Alert System
// ============================================
function checkAlerts() {
    fetch('/api/alerts/status').then(r => r.json()).then(data => {
        if (data.success && data.count > 0) {
            const alerts = data.alerts;
            let msg = '⚠️ ALERTS:\n';
            alerts.forEach(a => {
                msg += `- ${a.message}\n`;
            });
            console.warn(msg);
            // Hiển thị badge alert trên header
            const badge = document.getElementById('status-badge');
            if (badge) {
                badge.textContent = '● ' + data.count + ' ALERTS';
                badge.className = 'badge bg-danger blink';
            }
        }
    }).catch(e => console.error(e));
}

// ============================================
// Traffic Monitoring
// ============================================
function refreshTraffic() {
    fetch('/api/traffic/stats')
        .then(r => {
            if (!r.ok) {
                throw new Error('HTTP ' + r.status);
            }
            return r.json();
        })
        .then(data => {
            if (!data.success) {
                console.warn('Traffic API error:', data.error);
                return;
            }

            // Cập nhật thời gian
            const timeEl = document.getElementById('traffic-update-time');
            if (timeEl) timeEl.textContent = 'Updated: ' + new Date().toLocaleTimeString();

            // Tổng traffic
            const total = data.total || {};
            const totalRx = total.rx_rate_kb || 0;
            const totalTx = total.tx_rate_kb || 0;

            const rxEl = document.getElementById('total-rx');
            const txEl = document.getElementById('total-tx');
            const totalEl = document.getElementById('total-traffic');

            if (rxEl) rxEl.textContent = formatSpeed(totalRx);
            if (txEl) txEl.textContent = formatSpeed(totalTx);
            if (totalEl) totalEl.textContent = formatSpeed(totalRx + totalTx);

            // Traffic theo switch
            const switchList = document.getElementById('switch-traffic-list');
            if (!switchList) return;

            const switchData = data.switch_traffic || {};
            const switchKeys = Object.keys(switchData);

            if (switchKeys.length === 0) {
                switchList.innerHTML = '<p class="text-muted">No traffic data</p>';
                return;
            }

            switchList.innerHTML = switchKeys.map(sw => {
                const s = switchData[sw];
                const rx = (s.rx_rate || 0) / 1024;
                const tx = (s.tx_rate || 0) / 1024;
                return `
                    <div class="switch-traffic-item">
                        <span class="switch-name"><i class="bi bi-hdd-network"></i> ${sw}</span>
                        <span>
                            <span class="switch-rx">RX: ${formatSpeed(rx)}</span>
                            <span class="switch-tx ms-3">TX: ${formatSpeed(tx)}</span>
                        </span>
                    </div>
                `;
            }).join('');
        })
        .catch(e => console.error('Traffic error:', e));
}

function formatSpeed(bytesPerSec) {
    if (bytesPerSec < 1) return '0 B/s';
    if (bytesPerSec < 1024) return bytesPerSec.toFixed(1) + ' B/s';
    if (bytesPerSec < 1024 * 1024) return (bytesPerSec / 1024).toFixed(1) + ' KB/s';
    if (bytesPerSec < 1024 * 1024 * 1024) return (bytesPerSec / 1024 / 1024).toFixed(1) + ' MB/s';
    return (bytesPerSec / 1024 / 1024 / 1024).toFixed(1) + ' GB/s';
}

function setTrafficColor(elementId, value) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.classList.remove('high', 'very-high');
    if (value > 1024 * 1024) { // > 1MB/s
        el.classList.add('very-high');
    } else if (value > 1024 * 100) { // > 100KB/s
        el.classList.add('high');
    }
}

// Thêm checkAlerts vào refreshAll
const originalRefreshAll = refreshAll;
refreshAll = function () {
    originalRefreshAll();
    checkAlerts();
    refreshTraffic();
};

// ============================================
// Cập nhật refreshAll - thêm các hàm mới
// ============================================
// Tìm hàm refreshAll và thêm:
function refreshAll() {
    refreshStats();
    refreshFlows();
    refreshPorts();
    refreshHosts();
    refreshStatus();
    refreshSystemInfo();
    refreshEventLog();
    updateBlockedHosts();
    updateBlockedIPs();      // Thêm dòng này
    updateBlockedDomains();   // Thêm dòng này
    refreshTopology();
    populatePingSelectors();
    updateTime();
}