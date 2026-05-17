"""Path utilities for OpenBot Client."""

import os

FORBIDDEN_KEYWORDS = [
    "cookie", "password", "credential", ".env",
    "id_rsa", "id_ed25519", "wallet", "keystore",
    "shadow", "token", ".ssh/",
]


def outbox_dir() -> str:
    """Get the outbox directory (files ready for upload)."""
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = os.path.join(base, "outbox")
    os.makedirs(d, exist_ok=True)
    return d


def is_safe_path(path: str) -> bool:
    """Check if a path does not target sensitive locations."""
    path_lower = path.lower().replace("\\", "/")
    for kw in FORBIDDEN_KEYWORDS:
        if kw in path_lower:
            return False
    return True
