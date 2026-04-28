import subprocess
from notifier import send_slack

blocked_ips = set()

def block_ip(ip, safe_ips):
    if ip in safe_ips:
        print(f"[SAFE] Skipping block for {ip}")
        return False

    if ip in blocked_ips or ip == "unknown":
        print(f"[SKIP] Ignoring IP {ip}")
        return False

    print(f"[BLOCK] Blocking IP {ip}")
    send_slack(f"IP BLOCKED: {ip}")

    try:
        subprocess.run(
            ["iptables", "-I", "INPUT", "-p", "tcp", "--dport", "22", "-j", "ACCEPT"],
            check=False
        )

        subprocess.run(
            ["iptables", "-I", "INPUT", "-s", ip, "-j", "DROP"],
            check=True
        )

        blocked_ips.add(ip)
        return True

    except Exception as e:
        print(f"[ERROR] Failed to block IP {ip}: {e}")
        return False
