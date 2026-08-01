import os
from datetime import datetime
from typing import List, Dict, Optional
from guardianx.theme import green, cyan, yellow, red, bright, dim, bold, section, separator


class PDFReportGenerator:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.output_dir = self.config.get("pdf_output_dir", "reports")
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_incident_report(
        self,
        device_id: str,
        device_name: str,
        device_type: str,
        owner_id: str,
        events: List[dict],
        alerts: List[dict],
        network_info: dict = None,
        title: str = "GuardianX Incident Report",
    ) -> str:
        filename = f"incident_{device_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(self.output_dir, filename)

        lines = []
        lines.append("=" * 72)
        lines.append(f"  {title}")
        lines.append("=" * 72)
        lines.append("")
        lines.append(f"  Report Generated: {datetime.now().isoformat()}")
        lines.append(f"  Classification: CONFIDENTIAL")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  DEVICE INFORMATION")
        lines.append("-" * 72)
        lines.append(f"  Device ID:      {device_id}")
        lines.append(f"  Device Name:    {device_name}")
        lines.append(f"  Device Type:    {device_type}")
        lines.append(f"  Owner ID:       {owner_id}")
        lines.append(f"  Public IP:      {network_info.get('public_ip', 'N/A') if network_info else 'N/A'}")
        lines.append(f"  ISP:            {network_info.get('isp', 'N/A') if network_info else 'N/A'}")
        lines.append(f"  City:           {network_info.get('city', 'N/A') if network_info else 'N/A'}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  TIMELINE OF EVENTS")
        lines.append("-" * 72)
        for event in events:
            ts = event.get("timestamp", "N/A")
            etype = event.get("event_type", "UNKNOWN")
            desc = event.get("description", "")
            sev = event.get("severity", "INFO")
            sev_color = {"CRITICAL": "!!!", "WARNING": "!!", "INFO": "!!"}
            lines.append(f"  [{ts}] [{sev}] {etype}: {desc}")
            details = event.get("details", {})
            if details:
                for k, v in details.items():
                    lines.append(f"           {k}: {v}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  ALERTS")
        lines.append("-" * 72)
        if alerts:
            for alert in alerts:
                aid = alert.get("alert_id", "N/A")
                level = alert.get("level", "INFO")
                msg = alert.get("message", "")
                ts = alert.get("timestamp", "N/A")
                ack = "ACK" if alert.get("acknowledged") else "PENDING"
                lines.append(f"  [{aid}] [{level}] [{ack}] {ts} - {msg}")
        else:
            lines.append("  No alerts recorded.")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  CHAIN OF CUSTODY")
        lines.append("-" * 72)
        lines.append(f"  Evidence Hash: {self._compute_evidence_hash(events)}")
        lines.append(f"  Total Events:  {len(events)}")
        lines.append(f"  Total Alerts:  {len(alerts)}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  INVESTIGATOR NOTES")
        lines.append("-" * 72)
        lines.append("  ")
        lines.append("  ")
        lines.append("  ")
        lines.append("=" * 72)
        lines.append("  END OF REPORT")
        lines.append("=" * 72)

        content = "\n".join(lines)
        with open(filepath, "w") as f:
            f.write(content)

        return filepath

    def generate_fleet_report(
        self,
        devices: List[dict],
        title: str = "GuardianX Fleet Report",
    ) -> str:
        filename = f"fleet_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(self.output_dir, filename)

        lines = []
        lines.append("=" * 72)
        lines.append(f"  {title}")
        lines.append("=" * 72)
        lines.append(f"  Generated: {datetime.now().isoformat()}")
        lines.append(f"  Total Devices: {len(devices)}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  DEVICE INVENTORY")
        lines.append("-" * 72)
        lines.append(f"  {'Device ID':<18} {'Name':<20} {'Type':<12} {'Status':<10} {'Battery':<8}")
        lines.append(f"  {'-'*18} {'-'*20} {'-'*12} {'-'*10} {'-'*8}")
        for d in devices:
            lines.append(
                f"  {d.get('device_id','')[:18]:<18} "
                f"{d.get('name','')[:20]:<20} "
                f"{d.get('device_type','')[:12]:<12} "
                f"{d.get('status','')[:10]:<10} "
                f"{d.get('battery_level','N/A')}%".ljust(8)
            )
        lines.append("")

        lines.append("=" * 72)
        lines.append("  END OF REPORT")
        lines.append("=" * 72)

        content = "\n".join(lines)
        with open(filepath, "w") as f:
            f.write(content)

        return filepath

    def generate_recovery_report(
        self,
        device_id: str,
        device_name: str,
        events: List[dict],
        actions_taken: List[str],
        title: str = "GuardianX Recovery Report",
    ) -> str:
        filename = f"recovery_{device_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(self.output_dir, filename)

        lines = []
        lines.append("=" * 72)
        lines.append(f"  {title}")
        lines.append("=" * 72)
        lines.append("")
        lines.append(f"  Device:         {device_name} ({device_id})")
        lines.append(f"  Generated:      {datetime.now().isoformat()}")
        lines.append(f"  Actions Taken:  {len(actions_taken)}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  ACTIONS PERFORMED")
        lines.append("-" * 72)
        for action in actions_taken:
            lines.append(f"  [x] {action}")
        lines.append("")

        lines.append("-" * 72)
        lines.append("  EVENT TIMELINE")
        lines.append("-" * 72)
        for event in events:
            ts = event.get("timestamp", "N/A")
            etype = event.get("event_type", "UNKNOWN")
            desc = event.get("description", "")
            lines.append(f"  [{ts}] {etype}: {desc}")
        lines.append("")

        lines.append("=" * 72)
        lines.append("  END OF REPORT")
        lines.append("=" * 72)

        content = "\n".join(lines)
        with open(filepath, "w") as f:
            f.write(content)

        return filepath

    def _compute_evidence_hash(self, events: List[dict]) -> str:
        import hashlib
        import json
        payload = json.dumps(events, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode()).hexdigest()[:32]