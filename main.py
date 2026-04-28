import time
import threading
import yaml
from collections import deque, defaultdict

from monitor import follow, parse_log
from baseline import update_baseline
from detector import detect_anomaly
from blocker import block_ip, blocked_ips
from unbanner import schedule_unban, ip_offenses
from notifier import send_slack
from dashboard import start_dashboard, init_dashboard
from logger import log_action

# LOAD CONFIG
with open("config.yaml") as f:
    config = yaml.safe_load(f)

LOG_FILE = config["log_file"]
WINDOW_SIZE = config["window_size"]
BASELINE_WINDOW = config["baseline_window"]
BASELINE_INTERVAL = config["baseline_interval"]
ERROR_WINDOW = config["error_window"]

SAFE_IPS = set()

# WINDOWS
ip_windows = defaultdict(deque)
global_window = deque()
baseline_window = deque()
ip_errors = defaultdict(deque)

baseline_mean = 0
baseline_std = 1
last_baseline_update = time.time()

# CLEAN
def clean_old_entries(window, current_time, window_size):
    while window and current_time - window[0] > window_size:
        window.popleft()

# MAIN
def main():
    global baseline_mean, baseline_std, last_baseline_update

    print("Detector started (modular version)...")

    init_dashboard(global_window, ip_windows, blocked_ips)
    threading.Thread(target=start_dashboard, daemon=True).start()

    with open(LOG_FILE, "r") as f:
        loglines = follow(f)

        for line in loglines:
            parsed = parse_log(line)
            if not parsed:
                continue

            ip = parsed["ip"]

            if len(SAFE_IPS) == 0 and ip != "unknown":
                SAFE_IPS.add(ip)
                print(f"[SAFE] Learned safe IP: {ip}")

            now = parsed["timestamp"]
            path = parsed["path"]
            status = parsed["status"]

            global_window.append(now)
            ip_windows[ip].append(now)
            baseline_window.append(now)

            if status >= 400:
                ip_errors[ip].append(now)

            clean_old_entries(global_window, now, WINDOW_SIZE)
            clean_old_entries(ip_windows[ip], now, WINDOW_SIZE)
            clean_old_entries(baseline_window, now, BASELINE_WINDOW)
            clean_old_entries(ip_errors[ip], now, ERROR_WINDOW)

            global_rate = len(global_window)
            ip_rate = len(ip_windows[ip])
            error_count = len(ip_errors[ip])

            print(f"[INFO] GLOBAL: {global_rate} | IP {ip}: {ip_rate} | ERRORS: {error_count}")

            # BASELINE UPDATE
            if now - last_baseline_update >= BASELINE_INTERVAL:
                baseline_mean, baseline_std = update_baseline(baseline_window, BASELINE_WINDOW)
                print(f"[BASELINE] mean={baseline_mean:.2f}, std={baseline_std:.2f}")
                last_baseline_update = now

            # DETECTION
            z_score, ip_z = detect_anomaly(
                global_rate, ip_rate, error_count, baseline_mean, baseline_std
            )

            # GLOBAL ALERT
            if z_score > 3:
                print(f"[ANOMALY] GLOBAL spike (z={z_score:.2f})")
                send_slack(f" GLOBAL ATTACK DETECTED (z={z_score:.2f})")

                log_action(
                    "GLOBAL_ATTACK",
                    "ALL",
                    f"z={z_score:.2f}",
                    global_rate,
                    f"{baseline_mean:.2f}"
                )

            # IP DETECTION and  BLOCK
            if error_count > 10:
                if ip_z > 2:
                    if block_ip(ip, SAFE_IPS):
                        ip_offenses[ip] = ip_offenses.get(ip, 0) + 1
                        schedule_unban(ip)

                        log_action(
                            "BLOCK",
                            ip,
                            f"errors={error_count}, z={ip_z:.2f}",
                            ip_rate,
                            f"{baseline_mean:.2f}"
                        )
            else:
                if ip_z > 3:
                    if block_ip(ip, SAFE_IPS):
                        ip_offenses[ip] = ip_offenses.get(ip, 0) + 1
                        schedule_unban(ip)

                        log_action(
                            "BLOCK",
                            ip,
                            f"z={ip_z:.2f}",
                            ip_rate,
                            f"{baseline_mean:.2f}"
                        )

            # EXTRA ALERTS
            if error_count > 20:
                print(f"[ALERT] High error rate from {ip}")

            if "/admin" in path or "/login" in path:
                print(f"[WARNING] Suspicious endpoint: {path}")

            if status >= 400:
                print(f"[WARNING] Error response {status} from {ip}")


# RUN
if __name__ == "__main__":
    main()
