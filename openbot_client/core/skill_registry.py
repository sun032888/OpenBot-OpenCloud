"""Skill Registry — all registered local skills.

New skills must be registered here before they can be executed.
Unregistered skills are never executed.
"""

from skills.screenshot import ScreenshotSkill
from skills.find_file import FindFileSkill
from skills.send_file import SendFileSkill
from skills.zip_files import ZipFilesSkill
from skills.generate_docx import GenerateDocxSkill
from skills.browser_action import BrowserActionSkill


class SkillRegistry:
    def __init__(self):
        self._skills: dict[str, object] = {}

    def register(self, skill):
        self._skills[skill.name] = skill

    def get(self, name: str):
        return self._skills.get(name)

    def list_names(self) -> list[str]:
        return list(self._skills.keys())

    def has(self, name: str) -> bool:
        return name in self._skills


def create_default_registry() -> SkillRegistry:
    """Create and populate the registry with v0.1 skills."""
    reg = SkillRegistry()
    reg.register(ScreenshotSkill())
    reg.register(FindFileSkill())
    reg.register(SendFileSkill())
    reg.register(ZipFilesSkill())
    reg.register(GenerateDocxSkill())
    reg.register(BrowserActionSkill())
    return reg
