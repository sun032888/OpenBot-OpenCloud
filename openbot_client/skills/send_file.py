"""Send file skill — copies a file to the outbox for upload."""

import os
import shutil
from utils.paths import outbox_dir, is_safe_path


class SendFileSkill:
    name = "send_file"
    description = "Copy file to outbox for upload to OpenCloud"
    permission_level = "medium"
    require_confirm = True

    def validate(self, parameters: dict) -> bool:
        file_path = parameters.get("file_path", "")
        if not file_path:
            return False
        return is_safe_path(file_path)

    def execute(self, parameters: dict) -> dict:
        file_path = parameters.get("file_path", "")
        new_name = parameters.get("new_name", "")

        if not os.path.exists(file_path):
            return {
                "success": False,
                "message": f"File not found: {file_path}",
                "files": [],
                "metadata": {},
                "error": "File not found",
            }

        if not is_safe_path(file_path):
            return {
                "success": False,
                "message": "File path is not safe to access",
                "files": [],
                "metadata": {},
                "error": "Unsafe path",
            }

        dest_name = new_name if new_name else os.path.basename(file_path)
        dest_path = os.path.join(outbox_dir(), dest_name)

        # Handle duplicate names
        base, ext = os.path.splitext(dest_name)
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(outbox_dir(), f"{base}_{counter}{ext}")
            counter += 1

        shutil.copy2(file_path, dest_path)
        size_bytes = os.path.getsize(dest_path)

        return {
            "success": True,
            "message": f"File copied to outbox: {os.path.basename(dest_path)}",
            "files": [os.path.basename(dest_path)],
            "metadata": {
                "original_path": file_path,
                "dest_filename": os.path.basename(dest_path),
                "file_size_bytes": size_bytes,
            },
            "error": None,
        }

    def cleanup(self):
        pass
