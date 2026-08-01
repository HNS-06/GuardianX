import json
import hashlib
from datetime import datetime
from typing import List, Dict, Optional
from guardianx.theme import green, cyan, yellow, red, bright, dim


class AuditEntry:
    def __init__(
        self,
        log_id: str,
        user_id: str,
        action: str,
        resource: str,
        resource_id: str = "",
        details: dict = None,
        ip_address: str = "",
        user_agent: str = "",
        success: bool = True,
    ):
        self.log_id = log_id
        self.user_id = user_id
        self.action = action
        self.resource = resource
        self.resource_id = resource_id
        self.details = details or {}
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.success = success
        self.timestamp = datetime.now()
        self.hash_chain = ""
        self.previous_hash = ""

    def to_dict(self) -> dict:
        return {
            "log_id": self.log_id,
            "user_id": self.user_id,
            "action": self.action,
            "resource": self.resource,
            "resource_id": self.resource_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "success": self.success,
            "timestamp": self.timestamp.isoformat(),
            "hash_chain": self.hash_chain,
            "previous_hash": self.previous_hash,
        }


class AuditLogger:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.entries: List[AuditEntry] = []
        self.chain_hash = ""
        self.immutable = self.config.get("audit_immutable", True)
        self.max_entries = self.config.get("audit_max_entries", 100000)

    def log(
        self,
        user_id: str,
        action: str,
        resource: str,
        resource_id: str = "",
        details: dict = None,
        ip_address: str = "",
        user_agent: str = "",
        success: bool = True,
    ) -> AuditEntry:
        log_id = f"LOG-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        entry = AuditEntry(
            log_id=log_id,
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
        )

        payload = json.dumps(entry.to_dict(), sort_keys=True)
        entry.hash_chain = hashlib.sha256(
            f"{self.chain_hash}:{payload}".encode()
        ).hexdigest()
        entry.previous_hash = self.chain_hash
        self.chain_hash = entry.hash_chain

        self.entries.append(entry)

        if len(self.entries) > self.max_entries:
            self.entries = self.entries[-self.max_entries :]

        return entry

    def log_device_action(
        self,
        user_id: str,
        action: str,
        device_id: str,
        details: dict = None,
    ):
        return self.log(
            user_id=user_id,
            action=action,
            resource="device",
            resource_id=device_id,
            details=details or {},
        )

    def log_security_action(
        self,
        user_id: str,
        action: str,
        device_id: str,
        details: dict = None,
    ):
        return self.log(
            user_id=user_id,
            action=action,
            resource="security",
            resource_id=device_id,
            details=details or {},
        )

    def log_auth_event(
        self,
        user_id: str,
        action: str,
        success: bool = True,
        details: dict = None,
    ):
        return self.log(
            user_id=user_id,
            action=action,
            resource="auth",
            details=details or {},
            success=success,
        )

    def get_entries(
        self,
        user_id: str = None,
        action: str = None,
        resource: str = None,
        device_id: str = None,
        limit: int = 100,
    ) -> List[AuditEntry]:
        filtered = self.entries

        if user_id:
            filtered = [e for e in filtered if e.user_id == user_id]
        if action:
            filtered = [e for e in filtered if e.action == action]
        if resource:
            filtered = [e for e in filtered if e.resource == resource]
        if device_id:
            filtered = [
                e
                for e in filtered
                if e.resource_id == device_id
                or (
                    isinstance(e.details, dict)
                    and e.details.get("device_id") == device_id
                )
            ]

        return filtered[-limit:]

    def verify_chain(self) -> bool:
        if not self.entries:
            return True
        prev_hash = ""
        for entry in self.entries:
            payload = json.dumps(entry.to_dict(), sort_keys=True)
            expected = hashlib.sha256(
                f"{prev_hash}:{payload}".encode()
            ).hexdigest()
            if entry.hash_chain != expected:
                return False
            prev_hash = entry.hash_chain
        return True

    def export_audit_log(
        self,
        user_id: str = None,
        action: str = None,
        limit: int = 100,
    ) -> str:
        entries = self.get_entries(
            user_id=user_id, action=action, limit=limit
        )
        lines = []
        lines.append("=" * 72)
        lines.append("  GUARDIANX AUDIT LOG EXPORT")
        lines.append(f"  Generated: {datetime.now().isoformat()}")
        lines.append(f"  Chain Valid: {self.verify_chain()}")
        lines.append(f"  Total Entries: {len(entries)}")
        lines.append("=" * 72)
        for entry in entries:
            lines.append(
                f"[{entry.timestamp.isoformat()}] "
                f"[{entry.action}] "
                f"User: {entry.user_id} "
                f"Resource: {entry.resource}/{entry.resource_id} "
                f"Success: {entry.success}"
            )
            if entry.details:
                for k, v in entry.details.items():
                    lines.append(f"  {k}: {v}")
            lines.append(f"  Hash: {entry.hash_chain[:16]}...")
            lines.append("")
        return "\n".join(lines)

    def render_audit_log(self, limit: int = 20):
        entries = self.entries[-limit:]
        print(section("Audit Log"))
        print()
        if not entries:
            print(dim("  No audit entries recorded."))
            return

        headers = ["Time", "User", "Action", "Resource", "Success"]
        rows = []
        for e in entries:
            rows.append([
                e.timestamp.strftime("%H:%M:%S"),
                e.user_id[:12],
                e.action[:18],
                f"{e.resource}/{e.resource_id[:12]}",
                green("YES") if e.success else red("NO"),
            ])
        print(table(headers, rows, [10, 14, 20, 22, 10]))
        print()

        print(f"  {dim('Chain Integrity:')} {'✓ VALID' if self.verify_chain() else '✗ COMPROMISED'}")
        print(f"  {dim('Total Entries:')} {len(self.entries)}")
        print()