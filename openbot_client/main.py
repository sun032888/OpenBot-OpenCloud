"""OpenBot Client — local execution agent for OpenCloud.

This client:
- Connects to OpenCloud using device_id + device_token
- Polls for cloud-authorized tasks
- Executes registered Skills after Safety Guard checks
- Uploads results back to OpenCloud

This client does NOT:
- Store platform model API keys
- Handle billing logic
- Execute unregistered skills
- Bypass Safety Guard
- Call LLM APIs directly

Usage:
    python main.py
    python main.py --once     (process one batch and exit)
    python main.py --setup    (configure device)
    python main.py --silent   (no console output, for auto-start)
"""

import sys
import argparse
from client.config import get_config, save_config, load_config
from client.task_loop import TaskLoop


def cmd_setup():
    """Interactive device setup."""
    print("=== OpenBot Client Setup ===\n")
    cfg = load_config()

    cloud_url = input(f"Cloud URL [{cfg.get('cloud_url')}]: ").strip()
    if cloud_url:
        cfg["cloud_url"] = cloud_url

    device_id = input(f"Device ID [{cfg.get('device_id')}]: ").strip()
    if device_id:
        cfg["device_id"] = device_id

    device_token = input(f"Device Token [{cfg.get('device_token')}]: ").strip()
    if device_token:
        cfg["device_token"] = device_token

    poll = input(f"Poll interval seconds [{cfg.get('poll_interval_seconds', 5)}]: ").strip()
    if poll:
        cfg["poll_interval_seconds"] = int(poll)

    save_config(cfg)
    print(f"\nConfiguration saved to ~/.openbot/client_config.json")
    print(f"Device ID: {cfg['device_id']}")
    print(f"Cloud URL: {cfg['cloud_url']}")


def cmd_run(once: bool = False, silent: bool = False):
    """Run the task polling loop."""
    device_id = get_config("device_id")
    device_token = get_config("device_token")

    if not device_id or not device_token:
        if not silent:
            print("[main] Device not configured. Auto-registering...")
        from client.cloud_api import register_device
        if not register_device():
            if not silent:
                print("[main] Auto-registration failed. Run 'python main.py --setup'.")
            sys.exit(1)
        if not silent:
            print("[main] Auto-registration successful.")
        # Re-read config after registration
        device_id = get_config("device_id")
        device_token = get_config("device_token")

    if not silent:
        print(f"[main] OpenBot Client starting...")
        print(f"[main] Device: {device_id}")
        print(f"[main] Cloud: {get_config('cloud_url')}")

    loop = TaskLoop(
        poll_interval=get_config("poll_interval_seconds"),
        heartbeat_interval=get_config("heartbeat_interval_seconds"),
        silent=silent,
    )
    if once:
        n = loop.run_once()
        if not silent:
            print(f"[main] Processed {n} task(s)")
    else:
        loop.run_forever()


def main():
    parser = argparse.ArgumentParser(description="OpenBot Client")
    parser.add_argument("--setup", action="store_true", help="Configure device")
    parser.add_argument("--once", action="store_true", help="Poll once and exit")
    parser.add_argument("--silent", action="store_true", help="Run without console output (for auto-start)")
    args = parser.parse_args()

    if args.setup:
        cmd_setup()
    else:
        cmd_run(once=args.once, silent=args.silent)


if __name__ == "__main__":
    main()
