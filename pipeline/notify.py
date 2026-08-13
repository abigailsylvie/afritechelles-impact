import requests

def send_alert(message, webhook_url):
    if not webhook_url:
        print(f"[ALERT - no webhook configured] {message}")
        return

    try:
        requests.post(webhook_url, json={"text": message})
    except Exception as e:
        print(f"[ALERT] Failed to send notification: {e}")
        print(f"[ALERT] Original message: {message}")