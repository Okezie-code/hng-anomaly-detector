import time

LOG_FILE = "audit.log"

def log_action(action, ip, condition, rate, baseline, duration="N/A"):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    log_line = f"[{timestamp}] {action} {ip} | {condition} | rate={rate} | baseline={baseline} | duration={duration}\n"

    with open(LOG_FILE, "a") as f:
        f.write(log_line)
