"""Screenshot skill — captures the current screen."""

import os
from datetime import datetime
from utils.paths import outbox_dir


class ScreenshotSkill:
    name = "screenshot"
    description = "Capture current screen"
    permission_level = "low"
    require_confirm = False

    def validate(self, parameters: dict) -> bool:
        region = parameters.get("region", "full_screen")
        fmt = parameters.get("format", "png")
        return region in ("full_screen", "active_window") and fmt in ("png", "jpg")

    def execute(self, parameters: dict) -> dict:
        fmt = parameters.get("format", "png")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.{fmt}"
        filepath = os.path.join(outbox_dir(), filename)

        try:
            from PIL import ImageGrab
            img = ImageGrab.grab()
            img.save(filepath, format=fmt.upper())
            return {
                "success": True,
                "message": f"Screenshot saved to outbox/{filename}",
                "files": [filename],
                "metadata": {
                    "width": img.width,
                    "height": img.height,
                    "format": fmt,
                },
                "error": None,
            }
        except ImportError:
            return self._fallback(filepath, filename, fmt)

    def _fallback(self, filepath: str, filename: str, fmt: str) -> dict:
        """Fallback when PIL is not available — use Windows API."""
        import subprocess
        import platform
        if platform.system() == "Windows":
            tmp = os.path.join(os.environ.get("TEMP", "."), f"_screenshot_tmp.{fmt}")
            # Use PowerShell to take screenshot
            ps_cmd = (
                f'Add-Type -AssemblyName System.Windows.Forms;'
                f'[System.Windows.Forms.Screen]::PrimaryScreen.Bounds | '
                f'ForEach-Object {{ $bmp = New-Object System.Drawing.Bitmap($_.Width, $_.Height); '
                f'$g = [System.Drawing.Graphics]::FromImage($bmp); '
                f'$g.CopyFromScreen($_.Location, [System.Drawing.Point]::Empty, $_.Size); '
                f'$bmp.Save("{tmp}"); $g.Dispose(); $bmp.Dispose() }}'
            )
            subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True)
            if os.path.exists(tmp):
                os.rename(tmp, filepath)
                return {
                    "success": True,
                    "message": f"Screenshot saved to outbox/{filename}",
                    "files": [filename],
                    "metadata": {"method": "powershell_fallback", "format": fmt},
                    "error": None,
                }
        return {
            "success": False,
            "message": "Screenshot failed: PIL not available",
            "files": [],
            "metadata": {},
            "error": "PIL not installed",
        }

    def cleanup(self):
        pass
