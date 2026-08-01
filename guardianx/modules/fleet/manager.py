import json
from datetime import datetime
from typing import List, Dict, Optional
from guardianx.theme import green, cyan, yellow, red, bright, dim, bold, section, table, separator


class FleetGroup:
    def __init__(self, group_id: str, name: str, org_id: str = ""):
        self.group_id = group_id
        self.name = name
        self.org_id = org_id
        self.device_ids: List[str] = []
        self.tags: List[str] = []
        self.created_at = datetime.now()

    def add_device(self, device_id: str):
        if device_id not in self.device_ids:
            self.device_ids.append(device_id)

    def remove_device(self, device_id: str):
        if device_id in self.device_ids:
            self.device_ids.remove(device_id)

    def to_dict(self) -> dict:
        return {
            "group_id": self.group_id,
            "name": self.name,
            "org_id": self.org_id,
            "device_ids": self.device_ids,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "device_count": len(self.device_ids),
        }


class DeviceGroup:
    def __init__(self, name: str, tag_filters: Dict[str, str] = None):
        self.name = name
        self.tag_filters = tag_filters or {}
        self.matched_devices: List[str] = []

    def matches(self, device: dict) -> bool:
        for key, value in self.tag_filters.items():
            device_tags = device.get("tags", [])
            if isinstance(device_tags, str):
                device_tags = [device_tags]
            if value not in device_tags and device.get(key) != value:
                return False
        return True


class FleetManager:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.groups: Dict[str, FleetGroup] = {}
        self.devices: Dict[str, dict] = {}

    def create_group(
        self, name: str, org_id: str = "", group_id: str = None
    ) -> FleetGroup:
        gid = group_id or f"GRP-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        group = FleetGroup(gid, name, org_id)
        self.groups[gid] = group
        return group

    def delete_group(self, group_id: str) -> bool:
        if group_id in self.groups:
            del self.groups[group_id]
            return True
        return False

    def add_device_to_group(self, group_id: str, device_id: str) -> bool:
        group = self.groups.get(group_id)
        if group:
            group.add_device(device_id)
            return True
        return False

    def remove_device_from_group(self, group_id: str, device_id: str) -> bool:
        group = self.groups.get(group_id)
        if group:
            group.remove_device(device_id)
            return True
        return False

    def register_device(self, device: dict):
        self.devices[device.get("device_id", "")] = device

    def update_device(self, device_id: str, updates: dict):
        if device_id in self.devices:
            self.devices[device_id].update(updates)

    def get_group(self, group_id: str) -> Optional[FleetGroup]:
        return self.groups.get(group_id)

    def get_device(self, device_id: str) -> Optional[dict]:
        return self.devices.get(device_id)

    def get_devices_by_group(self, group_id: str) -> List[dict]:
        group = self.groups.get(group_id)
        if not group:
            return []
        return [
            self.devices[did]
            for did in group.device_ids
            if did in self.devices
        ]

    def get_devices_by_tag(self, tag: str) -> List[dict]:
        return [
            d for d in self.devices.values()
            if tag in d.get("tags", [])
        ]

    def bulk_operation(
        self, group_id: str, operation: str, **kwargs
    ) -> Dict:
        group = self.groups.get(group_id)
        if not group:
            return {"success": False, "error": "Group not found"}

        results = {"success": True, "operation": operation, "affected": 0}
        for device_id in group.device_ids:
            device = self.devices.get(device_id)
            if device:
                results["affected"] += 1
        return results

    def get_fleet_summary(self) -> dict:
        total = len(self.devices)
        groups = len(self.groups)
        by_type = {}
        by_status = {}
        for d in self.devices.values():
            dtype = d.get("device_type", "Unknown")
            status = d.get("status", "unknown")
            by_type[dtype] = by_type.get(dtype, 0) + 1
            by_status[status] = by_status.get(status, 0) + 1
        return {
            "total_devices": total,
            "total_groups": groups,
            "by_type": by_type,
            "by_status": by_status,
        }

    def render_fleet_dashboard(self):
        summary = self.get_fleet_summary()
        print(section("Fleet Management Dashboard"))
        print()
        print(f"  {bold('Total Devices:')} {summary['total_devices']}")
        print(f"  {bold('Total Groups:')} {summary['total_groups']}")
        print()

        if summary["by_type"]:
            print(f"  {bold('By Device Type:')}")
            for dtype, count in summary["by_type"].items():
                print(f"    {cyan(dtype):<20} {count}")
            print()

        if summary["by_status"]:
            print(f"  {bold('By Status:')}")
            for status, count in summary["by_status"].items():
                print(f"    {cyan(status):<20} {count}")
            print()

        if self.groups:
            print(f"  {bold('Groups:')}")
            headers = ["Group ID", "Name", "Devices", "Tags"]
            rows = []
            for gid, group in self.groups.items():
                rows.append([
                    gid[:14],
                    group.name[:18],
                    str(len(group.device_ids)),
                    ", ".join(group.tags[:3]),
                ])
            print(table(headers, rows, [16, 20, 10, 20]))
        print()