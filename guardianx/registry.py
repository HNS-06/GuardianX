import secrets
import json
from datetime import datetime
from typing import Dict, List, Optional
from guardianx.models import Device, DeviceType, DeviceStatus, TimelineEvent
from guardianx.crypto import (
    generate_device_id,
    generate_recovery_token,
    generate_api_key,
    generate_public_key,
    hash_data,
    generate_evidence_hash,
)
from guardianx.config import get_device_dir, get_data_dir


class DeviceRegistry:
    def __init__(self, config: dict):
        self.config = config
        self.devices: Dict[str, Device] = {}
        self.data_dir = get_data_dir(config)
        self._load_from_disk()

    def register_device(
        self,
        name: str,
        device_type: DeviceType,
        owner_id: str,
        metadata: dict = None,
    ) -> Device:
        device_id = generate_device_id()
        recovery_token = generate_recovery_token()
        api_key = generate_api_key()
        public_key = generate_public_key()

        device = Device(
            device_id=device_id,
            name=name,
            device_type=device_type,
            owner_id=owner_id,
            recovery_token=recovery_token,
            api_key=api_key,
            public_key=public_key,
            registered_at=datetime.now(),
            last_seen=datetime.now(),
            status=DeviceStatus.ONLINE,
            metadata=metadata or {},
        )

        self.devices[device_id] = device
        self._save_device(device)
        return device

    def unregister_device(self, device_id: str, token: str) -> bool:
        if device_id not in self.devices:
            return False
        device = self.devices[device_id]
        if device.recovery_token != token and device.api_key != token:
            return False
        del self.devices[device_id]
        return True

    def get_device(self, device_id: str) -> Optional[Device]:
        return self.devices.get(device_id)

    def get_devices_by_owner(self, owner_id: str) -> List[Device]:
        return [d for d in self.devices.values() if d.owner_id == owner_id]

    def find_device_by_token(self, token: str) -> Optional[Device]:
        for d in self.devices.values():
            if d.recovery_token == token or d.api_key == token:
                return d
        return None

    def update_location(self, device_id: str, location: str):
        device = self.devices.get(device_id)
        if device:
            device.last_location = location
            device.last_seen = datetime.now()

    def update_status(self, device_id: str, status: DeviceStatus):
        device = self.devices.get(device_id)
        if device:
            device.status = status
            device.last_seen = datetime.now()

    def update_network(self, device_id: str, network_info: dict):
        device = self.devices.get(device_id)
        if device:
            device.public_ip = network_info.get("public_ip")
            device.isp = network_info.get("isp")
            device.city = network_info.get("city")
            device.wifi_ssid = network_info.get("wifi_ssid")
            device.wifi_bssid = network_info.get("wifi_bssid")
            device.last_seen = datetime.now()

    def lock_device(self, device_id: str) -> bool:
        device = self.devices.get(device_id)
        if device:
            device.locked = True
            device.status = DeviceStatus.LOCKED
            device.last_seen = datetime.now()
            return True
        return False

    def unlock_device(self, device_id: str) -> bool:
        device = self.devices.get(device_id)
        if device:
            device.locked = False
            device.status = DeviceStatus.ONLINE
            device.last_seen = datetime.now()
            return True
        return False

    def set_recovery_message(self, device_id: str, message: str) -> bool:
        device = self.devices.get(device_id)
        if device:
            device.recovery_message = message
            return True
        return False

    def rotate_credentials(self, device_id: str) -> Optional[dict]:
        device = self.devices.get(device_id)
        if not device:
            return None
        device.recovery_token = generate_recovery_token()
        device.api_key = generate_api_key()
        return {
            "device_id": device_id,
            "new_recovery_token": device.recovery_token,
            "new_api_key": device.api_key,
        }

    def encrypt_device_data(self, device_id: str) -> bool:
        device = self.devices.get(device_id)
        if device:
            device.encrypted = True
            return True
        return False

    def list_all_devices(self) -> List[Device]:
        return list(self.devices.values())

    def get_statistics(self) -> dict:
        total = len(self.devices)
        online = sum(1 for d in self.devices.values() if d.status == DeviceStatus.ONLINE)
        offline = sum(1 for d in self.devices.values() if d.status == DeviceStatus.OFFLINE)
        locked = sum(1 for d in self.devices.values() if d.status == DeviceStatus.LOCKED)
        lost = sum(1 for d in self.devices.values() if d.status == DeviceStatus.LOST)
        return {
            "total": total,
            "online": online,
            "offline": offline,
            "locked": locked,
            "lost": lost,
        }

    def _save_device(self, device: Device):
        device_dir = get_device_dir(self.config, device.device_id)
        filepath = device_dir / "device.json"
        data = {
            "device_id": device.device_id,
            "name": device.name,
            "device_type": device.device_type.value,
            "owner_id": device.owner_id,
            "status": device.status.value,
            "recovery_token": device.recovery_token,
            "api_key": device.api_key,
            "public_key": device.public_key,
            "last_seen": device.last_seen.isoformat() if device.last_seen else None,
            "last_location": device.last_location,
            "battery_level": device.battery_level,
            "ip_address": device.ip_address,
            "wifi_ssid": device.wifi_ssid,
            "wifi_bssid": device.wifi_bssid,
            "public_ip": device.public_ip,
            "isp": device.isp,
            "city": device.city,
            "registered_at": device.registered_at.isoformat(),
            "encrypted": device.encrypted,
            "locked": device.locked,
            "recovery_message": device.recovery_message,
            "geofence_enabled": device.geofence_enabled,
            "geofence_radius": device.geofence_radius,
            "metadata": device.metadata,
        }
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

    def _load_from_disk(self):
        devices_dir = self.data_dir / "devices"
        if not devices_dir.exists():
            return
        for device_dir in devices_dir.iterdir():
            if not device_dir.is_dir():
                continue
            device_file = device_dir / "device.json"
            if not device_file.exists():
                continue
            try:
                with open(device_file, "r") as f:
                    data = json.load(f)
                device = Device(
                    device_id=data.get("device_id", ""),
                    name=data.get("name", ""),
                    device_type=DeviceType(data.get("device_type", "Phone")),
                    owner_id=data.get("owner_id", ""),
                    status=DeviceStatus(data.get("status", "online")),
                    recovery_token=data.get("recovery_token", ""),
                    api_key=data.get("api_key", ""),
                    public_key=data.get("public_key", ""),
                    last_seen=datetime.fromisoformat(data.get("last_seen"))
                    if data.get("last_seen")
                    else None,
                    last_location=data.get("last_location"),
                    battery_level=data.get("battery_level"),
                    ip_address=data.get("ip_address"),
                    wifi_ssid=data.get("wifi_ssid"),
                    wifi_bssid=data.get("wifi_bssid"),
                    public_ip=data.get("public_ip"),
                    isp=data.get("isp"),
                    city=data.get("city"),
                    registered_at=datetime.fromisoformat(data.get("registered_at"))
                    if data.get("registered_at")
                    else datetime.now(),
                    encrypted=data.get("encrypted", False),
                    locked=data.get("locked", False),
                    recovery_message=data.get("recovery_message", ""),
                    geofence_enabled=data.get("geofence_enabled", False),
                    geofence_radius=data.get("geofence_radius", 100.0),
                    metadata=data.get("metadata", {}),
                )
                self.devices[device.device_id] = device
            except Exception:
                continue