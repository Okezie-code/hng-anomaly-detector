import requests
import yaml

with open("config.yaml") as f:
    config = yaml.safe_load(f)

WEBHOOK = config["slack_webhook"]

def send_slack(message):
    try:
        requests.post(WEBHOOK, json={"text": message}, timeout=5)
    except Exception as e:
        print(f"[SLACK ERROR] {e}")
