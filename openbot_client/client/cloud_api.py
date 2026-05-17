"""OpenCloud API client.

Handles all communication with OpenCloud.
Does NOT contain billing logic or model API keys.
"""

import requests
from client.config import get_config


class UnauthorizedError(Exception):
    """Raised when the cloud returns 401 — device needs re-registration."""


def _cloud(method: str, path: str, **kwargs) -> dict | None:
    """Generic request to OpenCloud. Raises UnauthorizedError on 401."""
    base = get_config("cloud_url")
    url = f"{base}{path}"
    try:
        resp = requests.request(method, url, timeout=30, **kwargs)
        if resp.status_code == 401:
            raise UnauthorizedError(f"401 on {method} {path}")
        resp.raise_for_status()
        return resp.json()
    except UnauthorizedError:
        raise
    except requests.RequestException as e:
        print(f"[cloud_api] Request failed: {e}")
        return None


def fetch_tasks() -> list[dict]:
    """Poll OpenCloud for pending tasks assigned to this device."""
    device_id = get_config("device_id")
    device_token = get_config("device_token")
    if not device_id or not device_token:
        print("[cloud_api] device_id or device_token not configured")
        return []

    result = _cloud("POST", "/tasks/fetch", json={
        "device_id": device_id,
        "device_token": device_token,
    })
    if not result:
        return []
    return result.get("tasks", [])


def upload_result(
    task_id: str,
    status: str,
    result: dict | None = None,
    error: str | None = None,
    logs: list[str] | None = None,
    actual_tokens: int = 0,
) -> bool:
    """Upload task execution result to OpenCloud."""
    device_id = get_config("device_id")
    device_token = get_config("device_token")

    if not device_id or not device_token:
        print("[cloud_api] device_id or device_token not configured")
        return False

    payload: dict = {
        "task_id": task_id,
        "device_id": device_id,
        "device_token": device_token,
        "status": status,
        "result": result,
        "error": error,
        "actual_tokens": actual_tokens,
        "logs": logs or [],
    }

    resp = _cloud("POST", "/tasks/upload_result", json=payload)
    return resp is not None


# ── Dedicated client endpoints ──────────────────────────────────


def fetch_next_task() -> dict | None:
    """Fetch the next pending task for this device (GET endpoint)."""
    device_id = get_config("device_id")
    device_token = get_config("device_token")
    if not device_id or not device_token:
        print("[cloud_api] device_id or device_token not configured")
        return None

    result = _cloud("GET", f"/client/tasks/next?device_id={device_id}&device_token={device_token}")
    if not result:
        return None
    return result.get("task")


def complete_task(task_id: str, result: dict | None = None, actual_tokens: int = 0) -> bool:
    """Report task completion to OpenCloud."""
    device_token = get_config("device_token")
    if not device_token:
        print("[cloud_api] device_token not configured")
        return False

    payload = {
        "device_token": device_token,
        "result": result or {},
        "actual_tokens": actual_tokens,
    }
    resp = _cloud("POST", f"/client/tasks/{task_id}/complete", json=payload)
    return resp is not None


def fail_task(task_id: str, error: str = "Unknown error") -> bool:
    """Report task failure to OpenCloud."""
    device_token = get_config("device_token")
    if not device_token:
        print("[cloud_api] device_token not configured")
        return False

    payload = {
        "device_token": device_token,
        "error": error,
    }
    resp = _cloud("POST", f"/client/tasks/{task_id}/fail", json=payload)
    return resp is not None


def send_heartbeat() -> bool:
    """Send device heartbeat to OpenCloud to update last_seen."""
    device_id = get_config("device_id")
    device_token = get_config("device_token")
    if not device_id or not device_token:
        print("[cloud_api] device_id or device_token not configured")
        return False

    resp = _cloud("POST", "/client/heartbeat", json={
        "device_id": device_id,
        "device_token": device_token,
    })
    return resp is not None


# ── Auto re-registration ───────────────────────────────────────


def register_device(device_name: str = "", username: str = "") -> bool:
    """Auto-register user + device with OpenCloud. Updates client_config.json.

    Called when the client receives 401 (e.g. after OpenCloud restart wipes
    in-memory store) or when no credentials are configured yet.
    """
    import socket
    import platform

    if not device_name:
        device_name = socket.gethostname()
    if not username:
        username = f"auto_{device_name}"

    # 1. Create user (or get existing) — registration endpoints don't require
    #    device auth, but wrap in try/except to prevent infinite re-reg loops.
    try:
        resp = _cloud("POST", f"/users/create?username={username}&points=1000.0")
    except UnauthorizedError:
        print("[cloud_api] register_device: unexpected 401 on user create")
        return False
    if not resp:
        print("[cloud_api] register_device: failed to create user")
        return False
    user_id = resp.get("user_id")
    if not user_id:
        print("[cloud_api] register_device: no user_id in response")
        return False

    # 2. Register device
    os_name = platform.system()
    try:
        resp = _cloud("POST", "/devices/register", json={
            "user_id": user_id,
            "device_name": device_name,
            "os": os_name,
        })
    except UnauthorizedError:
        print("[cloud_api] register_device: unexpected 401 on device register")
        return False
    if not resp:
        print("[cloud_api] register_device: failed to register device")
        return False

    device_id = resp.get("device_id")
    device_token = resp.get("device_token")
    if not device_id or not device_token:
        print("[cloud_api] register_device: no device_id/device_token in response")
        return False

    # 3. Persist to config
    from client.config import load_config, save_config
    cfg = load_config()
    cfg["user_id"] = user_id
    cfg["device_id"] = device_id
    cfg["device_token"] = device_token
    save_config(cfg)

    print(f"[cloud_api] Registered: user={user_id} device={device_id} name={device_name}")
    return True
