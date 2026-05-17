"""OpenClaw adapter — bridge between OpenBot Client and OpenClaw Agent Engine.

Architecture:
    OpenCloud → OpenBot Client → openclaw_adapter → OpenClaw

The adapter ensures:
    1. OpenClaw only receives cloud-authorized tasks
    2. Safety Guard runs BEFORE any OpenClaw call
    3. OpenClaw cannot bypass billing
    4. OpenClaw cannot bypass OpenCloud

v0.1: Interface definition only. Real integration in v0.2+.
"""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class OpenClawCommand:
    """A command dispatched to OpenClaw for execution."""
    command_id: str
    task_id: str  # Original cloud task ID
    action: str
    parameters: dict = field(default_factory=dict)
    safety_checked: bool = False  # Must be True before execution


@dataclass
class OpenClawResult:
    """Result returned from OpenClaw execution."""
    command_id: str
    success: bool
    message: str
    files: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    error: str = ""


class OpenClawAdapter:
    """Adapter for calling OpenClaw as a local Agent execution engine.

    In v0.1 this is a STUB — interface definition only.
    v0.2+ will implement actual OpenClaw integration.
    """

    def __init__(self, openclaw_path: str | None = None):
        self.openclaw_path = openclaw_path
        self.available = False  # v0.1: always False

    def check_availability(self) -> bool:
        """Check if OpenClaw is installed and reachable."""
        # v0.2+: check for OpenClaw executable / API
        return self.available

    def execute(self, command: OpenClawCommand) -> OpenClawResult:
        """Execute a command via OpenClaw.

        PRECONDITION: command.safety_checked must be True.
        The caller (SkillExecutor) is responsible for running Safety Guard first.
        """
        if not command.safety_checked:
            return OpenClawResult(
                command_id=command.command_id,
                success=False,
                message="Safety check not performed — execution denied",
                error="SAFETY_CHECK_MISSING",
            )

        if not self.check_availability():
            return OpenClawResult(
                command_id=command.command_id,
                success=False,
                message="OpenClaw not available (v0.1 stub)",
                error="OPENCLAW_UNAVAILABLE",
            )

        # v0.2+: actual OpenClaw RPC / subprocess call
        return OpenClawResult(
            command_id=command.command_id,
            success=False,
            message="OpenClaw execution not implemented in v0.1",
            error="NOT_IMPLEMENTED",
        )

    def list_capabilities(self) -> list[str]:
        """List available OpenClaw agent capabilities."""
        # v0.2+: query OpenClaw for registered agents
        return []


# Singleton
adapter = OpenClawAdapter()
