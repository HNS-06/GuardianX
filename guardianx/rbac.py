from enum import Enum
from typing import Dict, Set, List, Optional
from guardianx.models import Role, User, Device


PERMISSIONS = {
    Role.OWNER: {
        "device:register",
        "device:unregister",
        "device:lock",
        "device:unlock",
        "device:wipe",
        "device:view",
        "device:locate",
        "device:encrypt",
        "device:rotate_credentials",
        "device:geofence",
        "device:recover",
        "alert:view",
        "alert:acknowledge",
        "alert:escalate",
        "timeline:view",
        "timeline:export",
        "dashboard:view",
        "dashboard:manage",
        "user:manage",
        "settings:view",
        "settings:modify",
        "report:generate",
        "report:export",
        "api:read",
        "api:write",
        "admin:full",
    },
    Role.ADMIN: {
        "device:register",
        "device:unregister",
        "device:lock",
        "device:unlock",
        "device:wipe",
        "device:view",
        "device:locate",
        "device:encrypt",
        "device:rotate_credentials",
        "device:geofence",
        "device:recover",
        "alert:view",
        "alert:acknowledge",
        "alert:escalate",
        "timeline:view",
        "timeline:export",
        "dashboard:view",
        "dashboard:manage",
        "user:view",
        "settings:view",
        "settings:modify",
        "report:generate",
        "report:export",
        "api:read",
        "api:write",
    },
    Role.ANALYST: {
        "device:view",
        "device:locate",
        "alert:view",
        "alert:acknowledge",
        "timeline:view",
        "timeline:export",
        "dashboard:view",
        "report:generate",
        "report:export",
        "api:read",
    },
    Role.VIEWER: {
        "device:view",
        "alert:view",
        "timeline:view",
        "dashboard:view",
        "report:generate",
        "api:read",
    },
}


class RBAC:
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.sessions: Dict[str, str] = {}

    def add_user(self, user: User):
        self.users[user.user_id] = user

    def authenticate(self, username: str, password: str) -> Optional[str]:
        for uid, user in self.users.items():
            if user.username == username:
                token = _secrets_token()
                self.sessions[token] = uid
                return token
        return None

    def get_user(self, token: str) -> Optional[User]:
        uid = self.sessions.get(token)
        if uid:
            return self.users.get(uid)
        return None

    def has_permission(self, token: str, permission: str) -> bool:
        user = self.get_user(token)
        if not user:
            return False
        return permission in PERMISSIONS.get(user.role, set())

    def can_view_device(self, token: str, device: Device, owner_id: str) -> bool:
        user = self.get_user(token)
        if not user:
            return False
        if user.role == Role.OWNER and user.user_id == owner_id:
            return True
        if user.role in (Role.ADMIN, Role.ANALYST, Role.VIEWER):
            return True
        return False

    def can_modify_device(self, token: str, device: Device, owner_id: str) -> bool:
        user = self.get_user(token)
        if not user:
            return False
        if user.role == Role.OWNER and user.user_id == owner_id:
            return True
        if user.role == Role.ADMIN:
            return True
        return False

    def can_manage_users(self, token: str) -> bool:
        user = self.get_user(token)
        if not user:
            return False
        return user.role in (Role.OWNER, Role.ADMIN)


def _secrets_token() -> str:
    import secrets as _secrets
    return _secrets.token_hex(32)