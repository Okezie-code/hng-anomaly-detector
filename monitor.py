import time
import json

def follow(file):
    file.seek(0, 2)
    while True:
        line = file.readline()
        if not line:
            time.sleep(0.1)
            continue
        yield line


def parse_log(line):
    try:
        data = json.loads(line)

        ip = data.get("source_ip") or "unknown"

        return {
            "ip": ip,
            "timestamp": time.time(),
            "path": data.get("path", ""),
            "status": data.get("status", 0)
        }
    except Exception:
        return None
