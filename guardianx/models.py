from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class DeviceType(Enum):
    PHONE = "Phone"
    LAPTOP = "Laptop"
    TABLET = "Tablet"
    RASPBERRY_PI = "Raspberry Pi"
    IOT = "IoT Device"
    WINDOWS = "Windows Device"
    LINUX = "Linux Device"
    MACOS = "macOS Device"


class DeviceStatus(Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    LOCKED = "locked"
    LOST = "lost"
    RECOVERED = "recovered"
    SECURE = "secure"


class AlertLevel(Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class Role(Enum):
    OWNER = "owner"
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


@dataclass
class Device:
    device_id: str
    name: str
    device_type: DeviceType
    owner_id: str
    status: DeviceStatus = DeviceStatus.ONLINE
    recovery_token: str = ""
    api_key: str = ""
    public_key: str = ""
    last_seen: Optional[datetime] = None
    last_location: Optional[str] = None
    battery_level: Optional[int] = None
    ip_address: Optional[str] = None
    wifi_ssid: Optional[str] = None
    wifi_bssid: Optional[str] = None
    public_ip: Optional[str] = None
    isp: Optional[str] = None
    city: Optional[str] = None
    registered_at: datetime = field(default_factory=datetime.now)
    encrypted: bool = False
    locked: bool = False
    recovery_message: str = ""
    geofence_enabled: bool = False
    geofence_radius: float = 100.0
    metadata: dict = field(default_factory=dict)


@dataclass
class TimelineEvent:
    record_id: str = ""
    device_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    event_type: str = ""
    description: str = ""
    details: dict = field(default_factory=dict)
    hash_chain: str = ""
    previous_hash: str = ""
    severity: str = "INFO"


@dataclass
class Alert:
    alert_id: str
    level: AlertLevel
    device_id: str
    message: str
    timestamp: datetime
    acknowledged: bool = False


@dataclass
class User:
    user_id: str
    username: str
    role: Role
    mfa_enabled: bool = False
    email: str = ""


@dataclass
class NetworkInfo:
    public_ip: str
    isp: str
    city: str
    region: str
    country: str
    wifi_ssid: str
    wifi_bssid: str
    wifi_channel: int
    bluetooth_beacons: list = field(default_factory=list)
    cell_tower: Optional[str] = None
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)


@dataclass
class EvidenceRecord:
    record_id: str
    device_id: str
    timestamp: datetime
    event_type: str
    data: dict
    hash_chain: str = ""
    previous_hash: str = ""