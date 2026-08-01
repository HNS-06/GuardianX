from datetime import datetime
from typing import List, Optional
from guardianx.models import NetworkInfo
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, section,
    table, info_row, status_dot, separator, panel, badge,
)


class NetworkIntelligence:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry
        self.network_history: dict = {}

    def record_network(self, device_id: str, network_info: dict) -> NetworkInfo:
        net = NetworkInfo(
            public_ip=network_info.get("public_ip", ""),
            isp=network_info.get("isp", ""),
            city=network_info.get("city", ""),
            region=network_info.get("region", ""),
            country=network_info.get("country", ""),
            wifi_ssid=network_info.get("wifi_ssid", ""),
            wifi_bssid=network_info.get("wifi_bssid", ""),
            wifi_channel=network_info.get("wifi_channel", 0),
            bluetooth_beacons=network_info.get("bluetooth_beacons", []),
            cell_tower=network_info.get("cell_tower"),
            first_seen=datetime.now(),
            last_seen=datetime.now(),
        )

        if device_id not in self.network_history:
            self.network_history[device_id] = []
        self.network_history[device_id].append(net)

        return net

    def get_network_history(self, device_id: str) -> List[NetworkInfo]:
        return self.network_history.get(device_id, [])

    def get_current_network(self, device_id: str) -> Optional[NetworkInfo]:
        history = self.network_history.get(device_id, [])
        return history[-1] if history else None

    def get_geolocation(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {}
        return {
            "public_ip": device.public_ip or "N/A",
            "isp": device.isp or "N/A",
            "city": device.city or "N/A",
            "region": "N/A",
            "country": "N/A",
            "approximate_location": f"{device.city or 'Unknown'}, {device.isp or 'Unknown ISP'}",
        }

    def analyze_network_changes(self, device_id: str) -> List[dict]:
        history = self.network_history.get(device_id, [])
        changes = []
        for i in range(1, len(history)):
            prev = history[i - 1]
            curr = history[i]
            if prev.public_ip != curr.public_ip:
                changes.append({
                    "type": "IP Change",
                    "from": prev.public_ip,
                    "to": curr.public_ip,
                    "timestamp": curr.last_seen.isoformat(),
                })
            if prev.wifi_ssid != curr.wifi_ssid:
                changes.append({
                    "type": "Wi-Fi Change",
                    "from": prev.wifi_ssid,
                    "to": curr.wifi_ssid,
                    "timestamp": curr.last_seen.isoformat(),
                })
        return changes

    def render_network_info(self, device_id: str):
        device = self.registry.get_device(device_id)
        if not device:
            print(red(f"Device {device_id} not found."))
            return

        print(section(f"Network Intelligence: {device.name}"))
        print()

        geo = self.get_geolocation(device_id)
        print(f"  {bold('Public Network')}")
        print(separator(50))
        print(info_row("Public IP", geo.get("public_ip", "N/A")))
        print(info_row("ISP", geo.get("isp", "N/A")))
        print(info_row("City", geo.get("city", "N/A")))
        print(info_row("Approx Location", geo.get("approximate_location", "N/A")))
        print()

        print(f"  {bold('Wi-Fi Network')}")
        print(separator(50))
        print(info_row("SSID", device.wifi_ssid or "N/A"))
        print(info_row("BSSID", device.wifi_bssid or "N/A"))
        print()

        print(f"  {bold('Device Connectivity')}")
        print(separator(50))
        print(info_row("IP Address", device.ip_address or "N/A"))
        print(info_row("Last Online", device.last_seen.strftime("%Y-%m-%d %H:%M:%S") if device.last_seen else "Never"))
        print(info_row("Status", status_dot(device.status.value)))
        print()

        changes = self.analyze_network_changes(device_id)
        if changes:
            print(f"  {bold('Recent Network Changes')}")
            print(separator(50))
            for c in changes[-5:]:
                print(f"  {cyan(c['type'])}: {c['from']} → {c['to']}")
                print(f"  {dim('    at')} {c['timestamp'][:19]}")
            print()