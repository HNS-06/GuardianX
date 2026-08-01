from datetime import datetime
from typing import List
from guardianx.models import TimelineEvent
from guardianx.crypto import generate_evidence_hash
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, section,
    table, info_row, status_dot, separator, panel, badge, box,
)


class EvidenceTimeline:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry
        self.events: List[TimelineEvent] = []
        self.chain_hash = ""

    def add_event(self, event_type: str, description: str, details: dict = None, severity: str = "INFO") -> TimelineEvent:
        event = TimelineEvent(
            record_id=f"EVT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            device_id=details.get("device_id", "") if details else "",
            timestamp=datetime.now(),
            event_type=event_type,
            description=description,
            details=details or {},
            severity=severity,
        )

        payload = {
            "event_type": event_type,
            "description": description,
            "details": details or {},
            "severity": severity,
        }
        event.hash_chain = generate_evidence_hash(payload, self.chain_hash)
        event.previous_hash = self.chain_hash
        self.chain_hash = event.hash_chain

        self.events.append(event)
        return event

    def get_events(self, device_id: str = None, limit: int = 50) -> List[TimelineEvent]:
        if device_id:
            filtered = [e for e in self.events if e.device_id == device_id]
            return filtered[-limit:]
        return self.events[-limit:]

    def get_events_by_type(self, event_type: str) -> List[TimelineEvent]:
        return [e for e in self.events if e.event_type == event_type]

    def verify_chain(self) -> bool:
        if not self.events:
            return True
        prev_hash = ""
        for event in self.events:
            payload = {
                "event_type": event.event_type,
                "description": event.description,
                "details": event.details,
                "severity": event.severity,
            }
            expected = generate_evidence_hash(payload, prev_hash)
            if event.hash_chain != expected:
                return False
            prev_hash = event.hash_chain
        return True

    def export_timeline(self, device_id: str = None) -> str:
        events = self.get_events(device_id)
        lines = []
        lines.append("=" * 70)
        lines.append("  GUARDIANX EVIDENCE TIMELINE EXPORT")
        lines.append(f"  Generated: {datetime.now().isoformat()}")
        lines.append(f"  Chain Valid: {self.verify_chain()}")
        lines.append("=" * 70)
        for event in events:
            lines.append(f"[{event.timestamp.isoformat()}] [{event.severity}] {event.event_type}: {event.description}")
            if event.details:
                for k, v in event.details.items():
                    lines.append(f"  {k}: {v}")
            lines.append(f"  Hash: {event.hash_chain[:16]}...")
            lines.append(f"  Prev: {event.previous_hash[:16] if event.previous_hash else 'N/A'}...")
            lines.append("")
        return "\n".join(lines)

    def render_timeline(self, device_id: str = None):
        events = self.get_events(device_id)
        print(section("Evidence Timeline"))
        print()
        if not events:
            print(dim("  No timeline events recorded."))
            return

        headers = ["Time", "Type", "Description", "Severity"]
        rows = []
        for e in events[-20:]:
            sev_color = {"INFO": green, "WARNING": yellow, "CRITICAL": red}.get(e.severity, bright)
            rows.append([
                e.timestamp.strftime("%H:%M:%S"),
                e.event_type[:18],
                e.description[:40],
                sev_color(e.severity),
            ])
        print(table(headers, rows, [10, 20, 42, 10]))
        print()

        print(f"  {dim('Chain Integrity:')} {'✓ VALID' if self.verify_chain() else '✗ COMPROMISED'}")
        print(f"  {dim('Total Events:')} {len(self.events)}")
        print(f"  {dim('Latest Hash:')} {dim(self.chain_hash[:32] + '...') if self.chain_hash else 'N/A'}")
        print()