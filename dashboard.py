from flask import Flask, jsonify
import time
import psutil

app = Flask(__name__)
START_TIME = time.time()

# Shared data (will be injected from main.py)
global_window = None
ip_windows = None
blocked_ips = None


# ======================
# INIT FROM MAIN
# ======================
def init_dashboard(g, ip_w, blocked):
    global global_window, ip_windows, blocked_ips
    global_window = g
    ip_windows = ip_w
    blocked_ips = blocked


# ======================
# API ROUTE (DATA)
# ======================
@app.route("/data")
def data():
    uptime = int(time.time() - START_TIME)

    # Top 5 IPs
    top_ips = sorted(
        ip_windows.items(),
        key=lambda x: len(x[1]),
        reverse=True
    )[:5]

    return jsonify({
        "uptime": uptime,
        "global_rps": len(global_window),
        "top_ips": {ip: len(reqs) for ip, reqs in top_ips},
        "blocked_ips": list(blocked_ips),
        "cpu": psutil.cpu_percent(),
        "memory": psutil.virtual_memory().percent
    })


# ======================
# DASHBOARD PAGE
# ======================
@app.route("/")
def dashboard():
    return """
<html>
<head>
    <title>HNG Dashboard</title>
</head>
<body>
    <h1>HNG Live Dashboard</h1>

    <p>Requests/sec: <span id="rps">0</span></p>
    <p>CPU: <span id="cpu">0</span></p>
    <p>Memory: <span id="memory">0</span></p>
    <p>Uptime: <span id="uptime">0</span></p>

    <h3>Top IPs</h3>
    <pre id="top_ips"></pre>

    <h3>Blocked IPs</h3>
    <pre id="blocked_ips"></pre>

    <script>
        async function loadData() {
            try {
                const res = await fetch('/data');
                const data = await res.json();

                document.getElementById('rps').innerText = data.global_rps;
                document.getElementById('cpu').innerText = data.cpu + "%";
                document.getElementById('memory').innerText = data.memory + "%";
                document.getElementById('uptime').innerText = data.uptime + "s";

                document.getElementById('top_ips').innerText =
                    JSON.stringify(data.top_ips, null, 2);

                document.getElementById('blocked_ips').innerText =
                    JSON.stringify(data.blocked_ips, null, 2);

            } catch (err) {
                console.error("Fetch error:", err);
            }
        }

        setInterval(loadData, 2000);
        loadData();
    </script>
</body>
</html>
"""


# ======================
# START SERVER
# ======================
def start_dashboard():
    app.run(host="0.0.0.0", port=5000)
