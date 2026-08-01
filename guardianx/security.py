from datetime import datetime
from typing import List, Optional
from guardianx.models import Device, DeviceStatus, Alert, AlertLevel
from guardianx.crypto import (
    generate_recovery_token,
    generate_api_key,
    encrypt_data,
    decrypt_data,
    hash_data,
    mask_sensitive,
)
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, section,
    table, info_row, status_dot, separator, panel, badge,
)


class RemoteSecurity:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry
        self.alerts: List[Alert] = []
        self.action_log: List[str] = []

    def report_lost(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        device.status = DeviceStatus.LOST
        device.locked = True
        device.last_seen = datetime.now()
        self.registry._save_device(device)

        alert = Alert(
            alert_id=f"ALT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            level=AlertLevel.CRITICAL,
            device_id=device_id,
            message=f"Device '{device.name}' reported as LOST. Lock initiated.",
            timestamp=datetime.now(),
        )
        self.alerts.append(alert)
        self.action_log.append(f"[{datetime.now().isoformat()}] Device {device_id} reported LOST")

        return {
            "success": True,
            "device_id": device_id,
            "actions_taken": ["lock", "alert_critical"],
            "message": "Device locked and alert generated",
        }

    def lock_device(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        device.locked = True
        device.status = DeviceStatus.LOCKED
        device.last_seen = datetime.now()
        self.registry._save_device(device)

        self.action_log.append(f"[{datetime.now().isoformat()}] Device {device_id} LOCKED remotely")
        return {"success": True, "device_id": device_id, "action": "locked"}

    def unlock_device(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        device.locked = False
        device.status = DeviceStatus.ONLINE
        device.last_seen = datetime.now()
        self.registry._save_device(device)

        self.action_log.append(f"[{datetime.now().isoformat()}] Device {device_id} UNLOCKED remotely")
        return {"success": True, "device_id": device_id, "action": "unlocked"}

    def wipe_device(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        self.action_log.append(f"[{datetime.now().isoformat()}] Device {device_id} WIPE initiated")
        return {"success": True, "device_id": device_id, "action": "wipe_initiated"}

    def display_recovery_message(self, device_id: str, message: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        device.recovery_message = message
        self.registry._save_device(device)

        self.action_log.append(f"[{datetime.now().isoformat()}] Recovery message set for {device_id}")
        return {"success": True, "device_id": device_id, "message": message}

    def rotate_credentials(self, device_id: str) -> dict:
        result = self.registry.rotate_credentials(device_id)
        if not result:
            return {"success": False, "error": "Device not found"}

        self.action_log.append(f"[{datetime.now().isoformat()}] Credentials rotated for {device_id}")
        return {"success": True, **result}

    def encrypt_sensitive_data(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        device.encrypted = True
        self.registry._save_device(device)

        self.action_log.append(f"[{datetime.now().isoformat()}] Data encrypted for {device_id}")
        return {"success": True, "device_id": device_id, "action": "encrypted"}

    def sign_out_all_services(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        self.action_log.append(f"[{datetime.now().isoformat()}] All services signed out for {device_id}")
        return {"success": True, "device_id": device_id, "action": "signed_out"}

    def trigger_notifications(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {"success": False, "error": "Device not found"}

        self.action_log.append(f"[{datetime.now().isoformat()}] Notifications triggered for {device_id}")
        return {"success": True, "device_id": device_id, "action": "notifications_sent"}

    def get_alerts(self) -> List[Alert]:
        return self.alerts

    def get_action_log(self) -> List[str]:
        return self.action_log

    def render_security_actions(self):
        print(section("Remote Security Actions"))
        print()
        print(f"  {badge('1', green)} Lock Device")
        print(f"  {badge('2', green)} Unlock Device")
        print(f"  {badge('3', yellow)} Wipe Device")
        print(f"  {badge('4', red)} Report Lost")
        print(f"  {badge('5', cyan)} Display Recovery Message")
        print(f"  {badge('6', cyan)} Rotate Credentials")
        print(f"  {badge('7', magenta)} Encrypt Sensitive Data")
        print(f"  {badge('8', magenta)} Sign Out All Services")
        print(f"  {badge('9', bright)} Trigger Notifications")
        print(f"  {badge('0', dim)} View Action Log")
        print(f"  {badge('B', dim)} Back")
        print()

    def render_alerts(self):
        print(section("Active Alerts"))
        print()
        if not self.alerts:
            print(dim("  No active alerts."))
            return
        headers = ["Alert ID", "Level", "Device", "Message", "Time"]
        rows = []
        for a in self.alerts:
            level_color = {"CRITICAL": red, "WARNING": yellow, "INFO": green}.get(a.level.value, bright)
            rows.append([
                a.alert_id[:12],
                level_color(a.level.value),
                a.device_id[:12],
                a.message[:35],
                a.timestamp.strftime("%H:%M:%S"),
            ])
        print(table(headers, rows, [14, 10, 14, 37, 10]))
        print()