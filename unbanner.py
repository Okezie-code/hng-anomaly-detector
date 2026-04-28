import threading
import subprocess
import yaml
from blocker import blocked_ips
from notifier import send_slack

with open("config.yaml") as f:
    config = yaml.safe_load(f)

UNBAN_SCHEDULE = config["unban_schedule"]

ip_offenses = {}

def unblock_ip(ip):
    print(f"[UNBLOCK] Unblocking IP {ip}")
    send_slack(f"IP UNBLOCKED: {ip}")

    try:
        subprocess.run(
            ["iptables", "-D", "INPUT", "-s", ip, "-j", "DROP"],
            check=False
        )
    except Exception as e:
        print(f"[ERROR] Failed to unblock {ip}: {e}")

    blocked_ips.discard(ip)

def schedule_unban(ip):
    offense_count = ip_offenses.get(ip, 1)

    if offense_count > len(UNBAN_SCHEDULE):
        print(f"[PERMANENT] IP {ip} permanently banned")
        send_slack(f" PERMANENT BAN: {ip}")
        return

    delay = UNBAN_SCHEDULE[offense_count - 1]

    print(f"[SCHEDULE] IP {ip} will be unbanned in {delay} seconds")

    timer = threading.Timer(delay, unblock_ip, args=[ip])
    timer.start()
