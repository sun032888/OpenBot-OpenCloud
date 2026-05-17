"""Browser action skill — Playwright-based web automation.

v0.2: Real Playwright implementation replacing v0.1 mock.
Supports open_url, get_title, screenshot actions.
"""

import os
import re
from datetime import datetime
from utils.paths import outbox_dir


# URL patterns that must NEVER be accessed
BLOCKED_URL_PATTERNS = [
    (re.compile(r'^file://', re.IGNORECASE), "file:// protocol is forbidden"),
    (re.compile(r'^javascript:', re.IGNORECASE), "javascript: protocol is forbidden"),
    (re.compile(r'https?://localhost[/:]', re.IGNORECASE), "localhost access is forbidden"),
    (re.compile(r'https?://127\.\d+\.\d+\.\d+', re.IGNORECASE), "loopback IP is forbidden"),
    (re.compile(r'https?://\[::1\]', re.IGNORECASE), "IPv6 loopback is forbidden"),
    (re.compile(r'https?://10\.\d+\.\d+\.\d+', re.IGNORECASE), "private network (10.x) is forbidden"),
    (re.compile(r'https?://172\.(1[6-9]|2\d|3[01])\.\d+\.\d+', re.IGNORECASE), "private network (172.16-31.x) is forbidden"),
    (re.compile(r'https?://192\.168\.\d+\.\d+', re.IGNORECASE), "private network (192.168.x) is forbidden"),
    (re.compile(r'https?://169\.254\.\d+\.\d+', re.IGNORECASE), "link-local address is forbidden"),
    (re.compile(r'https?://0\.0\.0\.0', re.IGNORECASE), "null address is forbidden"),
]

ALLOWED_ACTIONS = {"open_url", "get_title", "screenshot", "navigate", "click", "fill_form", "extract"}


def is_safe_url(url: str) -> tuple[bool, str]:
    """Check if a URL is safe to navigate to. Returns (safe, reason)."""
    if not url or not url.strip():
        return False, "Empty URL"

    lowered = url.strip().lower()

    # Allow browser built-in pages
    if lowered.startswith("about:") or lowered.startswith("data:"):
        return True, "ok"

    for pattern, reason in BLOCKED_URL_PATTERNS:
        if pattern.search(lowered):
            return False, reason

    return True, "ok"


class BrowserActionSkill:
    name = "browser_action"
    description = "Open browser and perform web automation via Playwright"
    permission_level = "medium"
    require_confirm = True

    def __init__(self):
        self._playwright = None
        self._browser = None

    def validate(self, parameters: dict) -> bool:
        action = parameters.get("action", "navigate")
        if action not in ALLOWED_ACTIONS:
            return False
        url = parameters.get("url", "")
        if url:
            safe, _ = is_safe_url(url)
            return safe
        return True

    def execute(self, parameters: dict) -> dict:
        action = parameters.get("action", "navigate")
        url = parameters.get("url", "about:blank")
        timeout = parameters.get("timeout", 30000)
        selector = parameters.get("selector", "")

        # URL safety check
        safe, reason = is_safe_url(url)
        if not safe:
            return {
                "success": False,
                "message": f"Blocked: {reason}",
                "files": [],
                "metadata": {"url": url, "blocked_reason": reason},
                "error": reason,
            }

        from playwright.sync_api import sync_playwright

        pw = sync_playwright().start()
        try:
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 720})
            page = context.new_page()

            try:
                if action in ("open_url", "navigate"):
                    resp = page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    title = page.title()
                    return {
                        "success": True,
                        "message": f"Browser action 'navigate' completed on {url}",
                        "files": [],
                        "metadata": {
                            "url": url,
                            "title": title,
                            "status_code": resp.status if resp else 0,
                        },
                        "error": None,
                    }

                elif action == "get_title":
                    page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    title = page.title()
                    return {
                        "success": True,
                        "message": f"Title retrieved: {title}",
                        "files": [],
                        "metadata": {"url": url, "title": title},
                        "error": None,
                    }

                elif action == "screenshot":
                    page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"browser_screenshot_{timestamp}.png"
                    filepath = os.path.join(outbox_dir(), filename)
                    page.screenshot(path=filepath, full_page=True)
                    title = page.title()
                    return {
                        "success": True,
                        "message": f"Browser screenshot saved to outbox/{filename}",
                        "files": [filename],
                        "metadata": {
                            "url": url,
                            "title": title,
                            "screenshot": filename,
                            "width": 1280,
                            "height": 720,
                        },
                        "error": None,
                    }

                elif action == "click":
                    page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    page.click(selector, timeout=timeout)
                    title = page.title()
                    return {
                        "success": True,
                        "message": f"Clicked '{selector}' on {url}",
                        "files": [],
                        "metadata": {"url": url, "selector": selector, "title": title},
                        "error": None,
                    }

                elif action == "fill_form":
                    page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    value = parameters.get("value", "")
                    page.fill(selector, value, timeout=timeout)
                    return {
                        "success": True,
                        "message": f"Filled '{selector}' with value on {url}",
                        "files": [],
                        "metadata": {"url": url, "selector": selector, "filled": True},
                        "error": None,
                    }

                elif action == "extract":
                    page.goto(url, timeout=timeout, wait_until="domcontentloaded")
                    elements = page.query_selector_all(selector)
                    texts = [el.inner_text() for el in elements]
                    return {
                        "success": True,
                        "message": f"Extracted {len(texts)} element(s) from {url}",
                        "files": [],
                        "metadata": {"url": url, "selector": selector, "texts": texts, "count": len(texts)},
                        "error": None,
                    }

            finally:
                context.close()
                browser.close()

        except Exception as e:
            return {
                "success": False,
                "message": str(e),
                "files": [],
                "metadata": {},
                "error": str(e),
            }
        finally:
            pw.stop()

    def cleanup(self):
        pass
