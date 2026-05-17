"""Generate docx skill — creates a Word document."""

import os
from datetime import datetime
from utils.paths import outbox_dir


class GenerateDocxSkill:
    name = "generate_docx"
    description = "Generate a Word document"
    permission_level = "low"
    require_confirm = False

    def validate(self, parameters: dict) -> bool:
        title = parameters.get("title", "")
        content = parameters.get("content", "")
        return bool(title or content)

    def execute(self, parameters: dict) -> dict:
        title = parameters.get("title", "Untitled Document")
        content = parameters.get("content", "")
        output_name = parameters.get("output_name", "")

        if not output_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_name = f"document_{timestamp}.docx"

        if not output_name.endswith(".docx"):
            output_name += ".docx"

        dest_path = os.path.join(outbox_dir(), output_name)

        # Handle duplicates
        base = output_name[:-5]
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(outbox_dir(), f"{base}_{counter}.docx")
            counter += 1

        try:
            from docx import Document
            doc = Document()
            doc.add_heading(title, level=0)
            doc.add_paragraph(content)
            doc.save(dest_path)
        except ImportError:
            return self._fallback_txt(dest_path, title, content)

        size_bytes = os.path.getsize(dest_path)
        return {
            "success": True,
            "message": f"Document saved to outbox: {os.path.basename(dest_path)}",
            "files": [os.path.basename(dest_path)],
            "metadata": {
                "title": title,
                "content_length": len(content),
                "file_size_bytes": size_bytes,
                "format": "docx",
            },
            "error": None,
        }

    def _fallback_txt(self, dest_path: str, title: str, content: str) -> dict:
        """Fallback: write as txt if python-docx is not installed."""
        txt_path = dest_path.replace(".docx", ".txt")
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"{title}\n\n{content}")
        size_bytes = os.path.getsize(txt_path)
        return {
            "success": True,
            "message": f"Document saved as txt (python-docx not installed): {os.path.basename(txt_path)}",
            "files": [os.path.basename(txt_path)],
            "metadata": {
                "title": title,
                "content_length": len(content),
                "file_size_bytes": size_bytes,
                "format": "txt (fallback)",
            },
            "error": None,
        }

    def cleanup(self):
        pass
