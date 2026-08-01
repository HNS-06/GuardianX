from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class PGDevice:
    device_id: str = ""
    name: str = ""
    device_type: str = ""
    owner_id: str = ""
    status: str = "online"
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
    encrypted: bool = False
    locked: bool = False
    recovery_message: str = ""
    geofence_enabled: bool = False
    geofence_radius: float = 100.0
    metadata: dict = field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class PGTimelineEvent:
    record_id: str = ""
    device_id: str = ""
    event_type: str = ""
    description: str = ""
    details: dict = field(default_factory=dict)
    severity: str = "INFO"
    created_at: Optional[datetime] = None


@dataclass
class PGAlert:
    alert_id: str = ""
    device_id: str = ""
    level: str = "INFO"
    message: str = ""
    acknowledged: bool = False
    created_at: Optional[datetime] = None


@dataclass
class PGUser:
    user_id: str = ""
    username: str = ""
    role: str = "viewer"
    mfa_enabled: bool = False
    email: str = ""


@dataclass
class PGNetworkInfo:
    public_ip: str = ""
    isp: str = ""
    city: str = ""
    region: str = ""
    country: str = ""
    wifi_ssid: str = ""
    wifi_bssid: str = ""
    wifi_channel: int = 0
    bluetooth_beacons: list = field(default_factory=list)
    cell_tower: Optional[str] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None


@dataclass
class PGEvidenceRecord:
    record_id: str = ""
    device_id: str = ""
    timestamp: Optional[datetime] = None
    event_type: str = ""
    data: dict = field(default_factory=dict)
    hash_chain: str = ""
    previous_hash: str = ""