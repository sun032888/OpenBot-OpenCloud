"""OpenBot Client configuration.

IMPORTANT: This file does NOT contain platform model API keys.
Only stores: user_token, device_id, device_token, cloud_url.
"""

import os
import json

CONFIG_DIR = os.path.expanduser("~/.openbot")
CONFIG_FILE = os.path.join(CONFIG_DIR, "client_config.json")

DEFAULTS = {
    "cloud_url": "http://127.0.0.1:8100/api/v1",
    "user_token": "",
    "device_id": "",
    "device_token": "",
    "poll_interval_seconds": 5,
    "heartbeat_interval_seconds": 30,
    "silent": False,
    "outbox_dir": "",
}


def load_config() -> dict:
    if not os.path.exists(CONFIG_FILE):
        return dict(DEFAULTS)
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    for k, v in DEFAULTS.items():
        cfg.setdefault(k, v)
    return cfg


def save_config(cfg: dict):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def get_config(key: str):
    cfg = load_config()
    return cfg.get(key, DEFAULTS.get(key))
