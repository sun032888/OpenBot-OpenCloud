"""Zip files skill — packs files into a zip archive."""

import os
import zipfile
from utils.paths import outbox_dir, is_safe_path


class ZipFilesSkill:
    name = "zip_files"
    description = "Pack files into a zip archive"
    permission_level = "medium"
    require_confirm = True

    def validate(self, parameters: dict) -> bool:
        file_paths = parameters.get("file_paths", [])
        if not file_paths:
            return False
        return all(is_safe_path(p) for p in file_paths)

    def execute(self, parameters: dict) -> dict:
        file_paths = parameters.get("file_paths", [])
        output_name = parameters.get("output_name", "archive.zip")

        # Validate all paths exist and are safe
        for fp in file_paths:
            if not os.path.exists(fp):
                return {
                    "success": False,
                    "message": f"File not found: {fp}",
                    "files": [],
                    "metadata": {},
                    "error": f"File not found: {fp}",
                }
            if not is_safe_path(fp):
                return {
                    "success": False,
                    "message": f"Unsafe path: {fp}",
                    "files": [],
                    "metadata": {},
                    "error": f"Unsafe path: {fp}",
                }

        if not output_name.endswith(".zip"):
            output_name += ".zip"

        dest_path = os.path.join(outbox_dir(), output_name)

        # Handle duplicates
        base = output_name[:-4]
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(outbox_dir(), f"{base}_{counter}.zip")
            counter += 1

        with zipfile.ZipFile(dest_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for fp in file_paths:
                arcname = os.path.basename(fp)
                zf.write(fp, arcname=arcname)

        size_bytes = os.path.getsize(dest_path)

        return {
            "success": True,
            "message": f"Archive created: {os.path.basename(dest_path)}",
            "files": [os.path.basename(dest_path)],
            "metadata": {
                "file_count": len(file_paths),
                "file_size_bytes": size_bytes,
                "output_name": os.path.basename(dest_path),
            },
            "error": None,
        }

    def cleanup(self):
        pass
