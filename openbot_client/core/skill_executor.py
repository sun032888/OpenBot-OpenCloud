"""Skill Executor — runs a skill after Safety Guard clearance.

In v0.2+, this will also route agent tasks to openclaw_adapter.
"""

from core.safety_guard import SafetyGuard
from core.skill_registry import SkillRegistry


class SkillExecutor:
    def __init__(self, registry: SkillRegistry, safety_guard: SafetyGuard):
        self.registry = registry
        self.safety_guard = safety_guard

    def execute(self, task_json: dict) -> dict:
        skill_name = task_json.get("skill_name", "")
        parameters = task_json.get("parameters", {})

        # Safety guard re-check (defense in depth)
        safe, reason = self.safety_guard.check(task_json)
        if not safe:
            return {
                "success": False,
                "message": reason,
                "files": [],
                "metadata": {},
                "error": reason,
            }

        # Look up skill
        skill = self.registry.get(skill_name)
        if not skill:
            msg = f"Unknown skill: {skill_name}"
            return {
                "success": False,
                "message": msg,
                "files": [],
                "metadata": {},
                "error": msg,
            }

        # Validate parameters
        if not skill.validate(parameters):
            msg = f"Invalid parameters for skill: {skill_name}"
            return {
                "success": False,
                "message": msg,
                "files": [],
                "metadata": {},
                "error": msg,
            }

        # Execute
        try:
            result = skill.execute(parameters)
            skill.cleanup()
            return result
        except Exception as e:
            skill.cleanup()
            return {
                "success": False,
                "message": str(e),
                "files": [],
                "metadata": {},
                "error": str(e),
            }
