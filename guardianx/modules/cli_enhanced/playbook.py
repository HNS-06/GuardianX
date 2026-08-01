import yaml
import json
from datetime import datetime
from typing import List, Dict, Optional
from guardianx.theme import green, cyan, yellow, red, bright, dim


class PlaybookStep:
    def __init__(
        self,
        action: str,
        target: str = "",
        params: dict = None,
        condition: str = "",
    ):
        self.action = action
        self.target = target
        self.params = params or {}
        self.condition = condition

    def to_dict(self) -> dict:
        return {
            "action": self.action,
            "target": self.target,
            "params": self.params,
            "condition": self.condition,
        }


class Playbook:
    def __init__(
        self,
        name: str,
        description: str = "",
        steps: List[PlaybookStep] = None,
    ):
        self.name = name
        self.description = description
        self.steps = steps or []
        self.created_at = datetime.now()
        self.execution_count = 0

    def add_step(self, step: PlaybookStep):
        self.steps.append(step)

    def remove_step(self, index: int) -> bool:
        if 0 <= index < len(self.steps):
            del self.steps[index]
            return True
        return False

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "execution_count": self.execution_count,
            "steps": [s.to_dict() for s in self.steps],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Playbook":
        playbook = cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
        )
        for step_data in data.get("steps", []):
            step = PlaybookStep(
                action=step_data.get("action", ""),
                target=step_data.get("target", ""),
                params=step_data.get("params", {}),
                condition=step_data.get("condition", ""),
            )
            playbook.add_step(step)
        return playbook


class PlaybookEngine:
    def __init__(self):
        self.playbooks: Dict[str, Playbook] = {}

    def create_playbook(
        self,
        name: str,
        description: str = "",
    ) -> Playbook:
        playbook = Playbook(name, description)
        self.playbooks[name] = playbook
        return playbook

    def get_playbook(self, name: str) -> Optional[Playbook]:
        return self.playbooks.get(name)

    def delete_playbook(self, name: str) -> bool:
        if name in self.playbooks:
            del self.playbooks[name]
            return True
        return False

    def execute(self, name: str, context: dict = None) -> Dict:
        playbook = self.playbooks.get(name)
        if not playbook:
            return {"success": False, "error": "Playbook not found"}

        context = context or {}
        results = []
        for i, step in enumerate(playbook.steps):
            if step.condition and not self._evaluate_condition(
                step.condition, context
            ):
                results.append(
                    {
                        "step": i,
                        "action": step.action,
                        "skipped": True,
                        "reason": "Condition not met",
                    }
                )
                continue

            results.append(
                {
                    "step": i,
                    "action": step.action,
                    "target": step.target,
                    "params": step.params,
                    "executed": True,
                }
            )

        playbook.execution_count += 1
        return {
            "success": True,
            "playbook": name,
            "steps_executed": len([r for r in results if r.get("executed")]),
            "steps_skipped": len([r for r in results if r.get("skipped")]),
            "results": results,
        }

    def _evaluate_condition(self, condition: str, context: dict) -> bool:
        try:
            return bool(eval(condition, {}, context))
        except Exception:
            return False

    def list_playbooks(self) -> List[str]:
        return list(self.playbooks.keys())

    def render_playbooks(self):
        print()
        print(f"  {'Name':<20} {'Description':<30} {'Steps':<8} {'Runs'}")
        print(f"  {'-'*20} {'-'*30} {'-'*8} {'-'*6}")
        for name, playbook in self.playbooks.items():
            print(
                f"  {name:<20} {playbook.description[:30]:<30} "
                f"{len(playbook.steps):<8} {playbook.execution_count}"
            )
        print()