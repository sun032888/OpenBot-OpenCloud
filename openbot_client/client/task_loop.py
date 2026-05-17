"""Main task polling loop.

Polls OpenCloud for tasks, executes them through the local pipeline:
  1. Safety Guard check
  2. Skill Registry lookup
  3. Skill execution (or openclaw_adapter for agent tasks)
  4. Result upload
"""

import time
from client.cloud_api import (
    fetch_next_task, complete_task, fail_task, send_heartbeat,
    UnauthorizedError, register_device,
)
from core.safety_guard import SafetyGuard
from core.skill_registry import SkillRegistry
from core.skill_executor import SkillExecutor

_BACKOFF_SEQUENCE = (1, 2, 4, 8, 16, 32, 60)
_MAX_BACKOFF = 60


class TaskLoop:
    def __init__(self, poll_interval: int = 5, heartbeat_interval: int = 30,
                 silent: bool = False):
        self.poll_interval = poll_interval
        self.heartbeat_interval = heartbeat_interval
        self.silent = silent
        self.safety_guard = SafetyGuard()
        self.registry = SkillRegistry()
        self.executor = SkillExecutor(self.registry, self.safety_guard)
        self.running = False
        self.consecutive_failures = 0
        self.last_heartbeat = 0.0

    def _log(self, msg: str):
        if not self.silent:
            print(msg)

    def _backoff_sleep(self):
        """Sleep with exponential backoff on consecutive failures."""
        wait = min(_MAX_BACKOFF, 2 ** (self.consecutive_failures - 1))
        time.sleep(wait)

    def _reset_backoff(self):
        self.consecutive_failures = 0

    def _maybe_heartbeat(self):
        """Send heartbeat if interval has elapsed. Re-registers on 401."""
        if self.heartbeat_interval <= 0:
            return
        now = time.time()
        if now - self.last_heartbeat >= self.heartbeat_interval:
            try:
                send_heartbeat()
            except UnauthorizedError:
                self._log("[task_loop] 401 on heartbeat, re-registering...")
                if register_device():
                    self._log("[task_loop] Re-registered OK")
            self.last_heartbeat = now

    def run_once(self) -> int:
        """Poll and process one task. Returns 1 if a task was processed, 0 otherwise."""
        try:
            task_json = fetch_next_task()
        except UnauthorizedError:
            self._log("[task_loop] 401 on fetch, re-registering...")
            if register_device():
                self._log("[task_loop] Re-registered OK")
            return 0

        if not task_json:
            return 0

        self._process_task(task_json)
        return 1

    def _process_task(self, task_json: dict):
        task_id = task_json.get("task_id", "unknown")
        skill_name = task_json.get("skill_name", "unknown")
        logs: list[str] = []

        self._log(f"\n[task_loop] Processing task: {task_id} | skill: {skill_name}")
        self._log(f"  raw_text: {task_json.get('raw_text', '')}")
        self._log(f"  executor_type: {task_json.get('executor_type', 'openbot_client')}")
        self._log(f"  capabilities: {task_json.get('required_capabilities', [])}")
        self._log(f"  permission_level: {task_json.get('permission_level', 'low')}")
        self._log(f"  require_confirm: {task_json.get('require_confirm', False)}")

        # Safety guard check
        safe, reason = self.safety_guard.check(task_json)
        logs.append(f"safety_check: {'passed' if safe else 'blocked'} — {reason}")
        if not safe:
            self._log(f"  BLOCKED: {reason}")
            fail_task(task_id, reason)
            return

        # Execute
        try:
            result = self.executor.execute(task_json)
            msg = result.get("message", "")
            logs.append(f"execution: success — {msg}")
            self._log(f"  SUCCESS: {msg}")
            actual_tokens = task_json.get("estimated_tokens", 0)
            complete_task(task_id, result=result, actual_tokens=actual_tokens)
        except Exception as e:
            logs.append(f"execution: failed — {e}")
            self._log(f"  FAILED: {e}")
            fail_task(task_id, str(e))

    def run_forever(self):
        """Blocking poll loop with exponential backoff and heartbeat."""
        self.running = True
        self.last_heartbeat = time.time()
        self._log(f"[task_loop] Starting poll loop (interval={self.poll_interval}s)")
        while self.running:
            try:
                self._maybe_heartbeat()
                n = self.run_once()
                if n == 0:
                    self._reset_backoff()
                    time.sleep(self.poll_interval)
                else:
                    self._reset_backoff()
            except KeyboardInterrupt:
                self._log("\n[task_loop] Stopped.")
                self.running = False
            except Exception as e:
                self.consecutive_failures += 1
                self._log(f"[task_loop] Error (failure #{self.consecutive_failures}): {e}")
                self._backoff_sleep()

    def stop(self):
        self.running = False
