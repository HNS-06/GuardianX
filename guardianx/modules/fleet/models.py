from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class FleetGroup:
    group_id: str = ""
    name: str = ""
    org_id: str = ""
    device_ids: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class DeviceGroup:
    name: str = ""
    tag_filters: dict = field(default_factory=dict)
    matched_devices: List[str] = field(default_factory=list)