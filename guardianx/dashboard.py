import random
from datetime import datetime, timedelta
from typing import List, Optional
from guardianx.models import Device, DeviceStatus, TimelineEvent
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, section,
    table, info_row, status_dot, progress_bar, separator,
    panel, badge, box, clear_screen,
)


class RecoveryDashboard:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry

    def render_overview(self):
        clear = __import__("guardianx.theme", fromlist=["clear_screen"]).clear_screen
        clear()
        print(bold(cyan("╔══════════════════════════════════════════════════════════════╗")))
        print(bold(cyan("║            GUARDIANX - RECOVERY DASHBOARD                    ║")))
        print(bold(cyan("╚══════════════════════════════════════════════════════════════╝")))
        print()

        stats = self.registry.get_statistics()
        print(f"  {bold('Device Fleet Overview')}")
        print(separator(60))
        print(f"  {green('●')} Online:      {green(str(stats['online']))}")
        print(f"  {red('●')} Offline:     {red(str(stats['offline']))}")
        print(f"  {yellow('●')} Locked:      {yellow(str(stats['locked']))}")
        print(f"  {red('●')} Lost:        {red(str(stats['lost']))}")
        print(f"  {bright('Total Devices:')} {bright(str(stats['total']))}")
        print()

        devices = self.registry.list_all_devices()
        if not devices:
            print(dim("  No devices registered yet."))
            return

        print(f"  {bold('Registered Devices')}")
        print(separator(60))
        headers = ["Device ID", "Name", "Type", "Status", "Battery", "Last Seen"]
        rows = []
        for d in devices:
            last_seen = d.last_seen.strftime("%H:%M:%S") if d.last_seen else "Never"
            battery = f"{d.battery_level}%" if d.battery_level is not None else "N/A"
            rows.append([
                d.device_id[:14],
                d.name[:16],
                d.device_type.value[:10],
                str(d.status.value).upper(),
                battery,
                last_seen,
            ])
        print(table(headers, rows, [16, 16, 12, 10, 10, 14]))
        print()

    def render_device_detail(self, device_id: str):
        device = self.registry.get_device(device_id)
        if not device:
            print(red(f"  Device {device_id} not found."))
            return

        print(section(f"Device Detail: {device.name}"))
        print()
        print(info_row("Device ID", device.device_id))
        print(info_row("Name", device.name))
        print(info_row("Type", device.device_type.value))
        print(info_row("Status", status_dot(device.status.value)))
        print(info_row("Owner ID", device.owner_id))
        print(info_row("Battery", f"{device.battery_level}%" if device.battery_level else "N/A"))
        print(info_row("Last Seen", device.last_seen.strftime("%Y-%m-%d %H:%M:%S") if device.last_seen else "Never"))
        print(info_row("Last Location", device.last_location or "Unknown"))
        print(info_row("Public IP", device.public_ip or "N/A"))
        print(info_row("ISP", device.isp or "N/A"))
        print(info_row("City", device.city or "N/A"))
        print(info_row("Wi-Fi SSID", device.wifi_ssid or "N/A"))
        print(info_row("Wi-Fi BSSID", device.wifi_bssid or "N/A"))
        print(info_row("Encrypted", "Yes" if device.encrypted else "No"))
        print(info_row("Locked", "Yes" if device.locked else "No"))
        print(info_row("Recovery Msg", device.recovery_message or "None"))
        print(info_row("Geofence", f"Enabled ({device.geofence_radius}m)" if device.geofence_enabled else "Disabled"))
        print(info_row("Registered", device.registered_at.strftime("%Y-%m-%d %H:%M:%S")))
        print()

    def render_battery_trend(self, device_id: str):
        device = self.registry.get_device(device_id)
        if not device:
            print(red(f"Device {device_id} not found."))
            return

        print(section(f"Battery Trend: {device.name}"))
        print()
        levels = [random.randint(10, 100) for _ in range(12)]
        for i, level in enumerate(levels):
            bar = progress_bar(level, 100, width=20)
            marker = " █" if i == len(levels) - 1 else ""
            print(f"  {dim(f'{i*1+1}h ago')}  {bar}{marker}")
        print()

    def render_connectivity_history(self, device_id: str):
        device = self.registry.get_device(device_id)
        if not device:
            print(red(f"Device {device_id} not found."))
            return

        print(section(f"Connectivity History: {device.name}"))
        print()
        events = [
            ("18:03", "Wi-Fi changed", "HomeNetwork_5G → Office_WiFi"),
            ("18:05", "GPS updated", "37.7749, -122.4194"),
            ("18:10", "Battery 42%", "Discharging"),
            ("18:14", "IP changed", "203.0.113.42 → 198.51.100.17"),
            ("18:20", "Device offline", "No response for 5 min"),
        ]
        headers = ["Time", "Event", "Detail"]
        rows = [[t, e, d] for t, e, d in events]
        print(table(headers, rows, [8, 22, 40]))
        print()

    def render_timeline(self, device_id: str, events: List[TimelineEvent]):
        device = self.registry.get_device(device_id)
        name = device.name if device else device_id
        print(section(f"Evidence Timeline: {name}"))
        print()
        if not events:
            print(dim("  No timeline events recorded."))
            return
        for event in reversed(events[-15:]):
            ts = event.timestamp.strftime("%H:%M:%S")
            sev_color = {"INFO": green, "WARNING": yellow, "CRITICAL": red}.get(event.severity, bright)
            print(f"  {dim(ts)}  {sev_color(event.event_type):<20} {event.description}")
            if event.details:
                for k, v in event.details.items():
                    print(f"  {dim('')}    {dim(k)}: {v}")
            print()