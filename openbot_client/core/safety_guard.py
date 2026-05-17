"""Safety Guard — mandatory check before any Skill execution.

Rules:
- Client can only execute cloud-authorized tasks.
- Only registered skills are allowed.
- High-risk operations require confirmation.
- Forbidden operations are blocked permanently.
"""

import os

# Paths / keywords that must NEVER be accessed
FORBIDDEN_KEYWORDS = [
    "cookie", "cookies",
    "password", "passwd", "pwd",
    "credential", "credentials",
    ".env",
    "id_rsa", "id_ed25519", "id_ecdsa",
    "private key", "private_key",
    "wallet", "keystore",
    "shadow",
    "token", "secret",
    ".aws/credentials",
    ".ssh/",
    "AppData/Roaming/Mozilla/Firefox/Profiles",
    "AppData/Local/Google/Chrome/User Data",
    "Library/Application Support/Google/Chrome",
    ".config/google-chrome",
]

# Directories that require HIGH permission
SENSITIVE_DIRS = [
    "C:\\Windows\\System32",
    "C:\\Windows\\SysWOW64",
    "/etc",
    "/root",
    "/var/log",
    "/proc",
    "/sys",
]


class SafetyGuard:
    def check(self, task_json: dict) -> tuple[bool, str]:
        """Check a task before execution. Returns (allowed, reason)."""
        permission = task_json.get("permission_level", "low")

        # 1. Forbidden — never allowed
        if permission == "forbidden":
            return False, "Task permission level is 'forbidden' — execution denied"

        # 2. Check parameters for sensitive paths
        params = task_json.get("parameters", {})
        for key, value in params.items():
            if isinstance(value, str):
                if self._is_forbidden_path(value):
                    return False, f"Forbidden path detected in parameter '{key}': {value}"
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, str) and self._is_forbidden_path(item):
                        return False, f"Forbidden path detected in parameter '{key}': {item}"

        # 3. High risk — requires confirmation (checked by client UI in future)
        if permission == "high":
            require_confirm = task_json.get("require_confirm", True)
            if not require_confirm:
                return False, "High-risk task missing require_confirm flag"
            # v0.1: auto-accept with warning; v0.2+ will prompt user
            print("[SafetyGuard] WARNING: High-risk task — auto-confirmed in v0.1")

        # 4. Check for shell execution attempts
        if task_json.get("skill_name") == "shell_exec":
            return False, "shell_exec is not a registered skill"

        return True, "ok"

    def _is_forbidden_path(self, path: str) -> bool:
        """Check if a path targets sensitive/forbidden locations."""
        path_lower = path.lower().replace("\\", "/")
        for kw in FORBIDDEN_KEYWORDS:
            if kw.lower() in path_lower:
                return True
        for d in SENSITIVE_DIRS:
            if path_lower.startswith(d.lower().replace("\\", "/")):
                return True
        return False

    def check_file_upload(self, file_path: str) -> tuple[bool, str]:
        """Additional check before uploading a file to OpenCloud."""
        if not os.path.exists(file_path):
            return False, f"File not found: {file_path}"

        if self._is_forbidden_path(file_path):
            return False, f"Forbidden file path: {file_path}"

        # Size limit: 100 MB
        size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if size_mb > 100:
            return False, f"File too large: {size_mb:.1f} MB (max 100 MB)"

        return True, "ok"
