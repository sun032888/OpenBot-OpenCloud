"""Client-side task model (mirrors OpenCloud Task schema)."""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Task:
    task_id: str = ""
    user_id: str = ""
    device_id: str = ""
    source: str = "api"
    raw_text: str = ""
    intent: str = ""
    skill_name: str = ""
    parameters: dict = field(default_factory=dict)
    require_model: bool = False
    routing_mode: str = "standard"
    model_provider: str = ""
    model_used: str = ""
    executor_type: str = "openbot_client"
    required_capabilities: list = field(default_factory=list)
    task_size: str = "small"
    estimated_tokens: int = 0
    actual_tokens: int = 0
    billing_id: str = ""
    billing_status: str = ""
    estimated_points_min: float = 0.0
    estimated_points_max: float = 0.0
    actual_points: float = 0.0
    budget_limit_points: float = 0.0
    permission_level: str = "low"
    require_confirm: bool = False
    permission_status: str = "pending"
    rejection_reason: str = ""
    priority: str = "normal"
    timeout_seconds: int = 120
    status: str = "pending"
    created_at: str = ""
    updated_at: str = ""
    started_at: str = ""
    finished_at: str = ""
    error: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> Task:
        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in data.items() if k in valid_keys})
