"""Find file skill — searches for files matching a pattern."""

import os
import glob as glob_module
from utils.paths import is_safe_path


class FindFileSkill:
    name = "find_file"
    description = "Search for files by name pattern"
    permission_level = "low"
    require_confirm = False

    def validate(self, parameters: dict) -> bool:
        directory = parameters.get("directory", ".")
        return is_safe_path(directory)

    def execute(self, parameters: dict) -> dict:
        pattern = parameters.get("pattern", "*")
        directory = parameters.get("directory", os.path.expanduser("~"))
        max_depth = parameters.get("max_depth", 3)
        max_results = parameters.get("max_results", 20)

        if not is_safe_path(directory):
            return {
                "success": False,
                "message": "Directory is not safe to search",
                "files": [],
                "metadata": {},
                "error": "Unsafe directory",
            }

        # Build search path
        if "*" not in pattern and "?" not in pattern:
            pattern = f"*{pattern}*"

        results = []
        for root, dirs, _files in os.walk(directory):
            depth = root.replace(directory, "").count(os.sep)
            if depth > max_depth:
                dirs.clear()
                continue
            search_pattern = os.path.join(root, pattern)
            for match in glob_module.glob(search_pattern):
                if len(results) >= max_results:
                    break
                rel_path = os.path.relpath(match, directory)
                results.append(rel_path)
            if len(results) >= max_results:
                break

        return {
            "success": True,
            "message": f"Found {len(results)} file(s) matching '{pattern}'",
            "files": results,
            "metadata": {
                "pattern": pattern,
                "directory": directory,
                "match_count": len(results),
                "max_results": max_results,
            },
            "error": None,
        }

    def cleanup(self):
        pass
