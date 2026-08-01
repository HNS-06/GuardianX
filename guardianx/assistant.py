from datetime import datetime
from typing import List, Optional
from guardianx.models import TimelineEvent
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, section,
    table, info_row, status_dot, separator, panel, badge,
)


class AIRecoveryAssistant:
    def __init__(self, config: dict, registry, timeline):
        self.config = config
        self.registry = registry
        self.timeline = timeline

    def process_query(self, query: str) -> str:
        q = query.lower().strip()

        if any(w in q for w in ["where", "location", "last seen", "last seen"]):
            return self._answer_last_location(q)
        elif any(w in q for w in ["offline", "disconnected", "stopped"]):
            return self._answer_offline(q)
        elif any(w in q for w in ["network", "wifi", "connected", "ssid"]):
            return self._answer_network(q)
        elif any(w in q for w in ["moved", "move", "distance", "significant"]):
            return self._answer_movement(q)
        elif any(w in q for w in ["report", "generate", "incident", "summary"]):
            return self._answer_report(q)
        elif any(w in q for w in ["battery", "charge", "power"]):
            return self._answer_battery(q)
        elif any(w in q for w in ["status", "health", "condition"]):
            return self._answer_status(q)
        elif any(w in q for w in ["alert", "warning", "critical", "notification"]):
            return self._answer_alerts(q)
        elif any(w in q for w in ["help", "commands", "what can"]):
            return self._answer_help()
        else:
            return self._answer_unknown(query)

    def _answer_last_location(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Last Known Location Analysis')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        for d in devices:
            loc = d.last_location or "Unknown"
            seen = d.last_seen.strftime("%Y-%m-%d %H:%M:%S") if d.last_seen else "Never"
            lines.append(f"  {cyan(d.name)} ({d.device_id[:12]}...)")
            lines.append(f"    Location: {loc}")
            lines.append(f"    Last Seen: {seen}")
            lines.append(f"    Status: {status_dot(d.status.value)}")
            lines.append("")
        return "\n".join(lines)

    def _answer_offline(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Offline Device Analysis')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        offline = [d for d in devices if d.status.value == "offline"]
        if not offline:
            lines.append("  All devices are currently online.")
        else:
            for d in offline:
                last_seen = d.last_seen.strftime("%Y-%m-%d %H:%M:%S") if d.last_seen else "Never"
                lines.append(f"  {red(d.name)} ({d.device_id[:12]}...)")
                lines.append(f"    Last Online: {last_seen}")
                lines.append(f"    Battery: {d.battery_level}%")
                lines.append("")
        return "\n".join(lines)

    def _answer_network(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Network Connection History')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        for d in devices:
            lines.append(f"  {cyan(d.name)}")
            lines.append(f"    Wi-Fi SSID: {d.wifi_ssid or 'N/A'}")
            lines.append(f"    Wi-Fi BSSID: {d.wifi_bssid or 'N/A'}")
            lines.append(f"    Public IP: {d.public_ip or 'N/A'}")
            lines.append(f"    ISP: {d.isp or 'N/A'}")
            lines.append(f"    City: {d.city or 'N/A'}")
            lines.append("")
        return "\n".join(lines)

    def _answer_movement(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Movement Analysis')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        for d in devices:
            loc = d.last_location or "Unknown"
            lines.append(f"  {cyan(d.name)}")
            lines.append(f"    Current Location: {loc}")
            lines.append(f"    GPS: {d.last_location or 'No GPS data'}")
            lines.append("")
        return "\n".join(lines)

    def _answer_report(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Recovery Report Summary')}")
        lines.append(separator(50))
        stats = self.registry.get_statistics()
        lines.append(f"  Total Devices: {stats['total']}")
        lines.append(f"  Online: {green(str(stats['online']))}")
        lines.append(f"  Offline: {red(str(stats['offline']))}")
        lines.append(f"  Locked: {yellow(str(stats['locked']))}")
        lines.append(f"  Lost: {red(str(stats['lost']))}")
        lines.append(f"  Timeline Events: {len(self.timeline.events)}")
        lines.append(f"  Chain Valid: {self.timeline.verify_chain()}")
        lines.append(f"  Generated: {datetime.now().isoformat()}")
        lines.append("")
        return "\n".join(lines)

    def _answer_battery(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Battery Status Overview')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        for d in devices:
            bat = d.battery_level
            if bat is not None:
                color = green if bat > 50 else yellow if bat > 20 else red
                lines.append(f"  {cyan(d.name)}: {color(f'{bat}%')} {progress_bar(bat, 100, width=15)}")
            else:
                lines.append(f"  {cyan(d.name)}: N/A")
        lines.append("")
        return "\n".join(lines)

    def _answer_status(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Device Health Overview')}")
        lines.append(separator(50))
        devices = self.registry.list_all_devices()
        for d in devices:
            lines.append(f"  {cyan(d.name)} ({d.device_type.value})")
            lines.append(f"    Status: {status_dot(d.status.value)}")
            lines.append(f"    Encrypted: {'Yes' if d.encrypted else 'No'}")
            lines.append(f"    Locked: {'Yes' if d.locked else 'No'}")
            lines.append(f"    Geofence: {'Enabled' if d.geofence_enabled else 'Disabled'}")
            lines.append("")
        return "\n".join(lines)

    def _answer_alerts(self, query: str) -> str:
        lines = []
        lines.append(f"  {bold('Alert Summary')}")
        lines.append(separator(50))
        alerts = self.registry  # placeholder - will use actual alerts
        lines.append(f"  Total Alerts: Check security module")
        lines.append("")
        return "\n".join(lines)

    def _answer_help(self) -> str:
        lines = []
        lines.append(f"  {bold('AI Recovery Assistant - Available Commands')}")
        lines.append(separator(50))
        lines.append(f"  {cyan('Where was my device last seen?')} - Show last known locations")
        lines.append(f"  {cyan('When did it go offline?')} - Show offline device analysis")
        lines.append(f"  {cyan('What network was it connected to?')} - Show network history")
        lines.append(f"  {cyan('Has it moved significantly?')} - Show movement analysis")
        lines.append(f"  {cyan('Generate a recovery report.')} - Show recovery summary")
        lines.append(f"  {cyan('Battery status')} - Show battery levels")
        lines.append(f"  {cyan('Device status/health')} - Show device health overview")
        lines.append(f"  {cyan('Alerts')} - Show alert summary")
        lines.append(f"  {cyan('Help')} - Show this help")
        lines.append("")
        return "\n".join(lines)

    def _answer_unknown(self, query: str) -> str:
        return f"  {yellow('I did not understand that query.')}\n  {dim('Type "help" to see available commands.')}\n"

    def render_assistant(self):
        print(section("AI Recovery Assistant"))
        print()
        print(f"  {dim('Ask me anything about your devices:')}")
        print(f"  {dim('Examples:')}")
        print(f"    • Where was my device last seen?")
        print(f"    • When did it go offline?")
        print(f"    • What network was it connected to?")
        print(f"    • Has it moved significantly?")
        print(f"    • Generate a recovery report.")
        print(f"    • Battery status")
        print(f"    • Device status")
        print(f"    • Help")
        print()