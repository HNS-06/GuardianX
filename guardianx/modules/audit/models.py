from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AuditEntry:
    log_id: str = ""
    user_id: str = ""
    action: str = ""
    resource: str = ""
    resource_id: str = ""
    details: dict = field(default_factory=dict)
    ip_address: str = ""
    user_agent: str = ""
    success: bool = True
    timestamp: datetime = field(default_factory=datetime.now)
    hash_chain: str = ""
    previous_hash: str = ""