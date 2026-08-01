import json
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime
from guardianx.config import load_config


class PostgresClient:
    def __init__(self, config: dict = None):
        self.config = config or load_config()
        self.pool = None
        self.enabled = self.config.get("postgres_enabled", False)
        self.dsn = self.config.get(
            "postgres_dsn",
            "postgresql://guardianx:guardianx@localhost:5432/guardianx",
        )

    async def connect(self):
        try:
            import asyncpg
            self.pool = await asyncpg.create_pool(
                dsn=self.dsn,
                min_size=1,
                max_size=10,
                command_timeout=30,
            )
            await self._run_migrations()
            return True
        except ImportError:
            return False
        except Exception:
            return False

    async def disconnect(self):
        if self.pool:
            await self.pool.close()
            self.pool = None

    async def _run_migrations(self):
        if not self.pool:
            return
        from guardianx.modules.postgres.migrations import MIGRATIONS
        async with self.pool.acquire() as conn:
            for name, sql in MIGRATIONS.items():
                await conn.execute(sql)

    async def register_device(self, device_data: dict) -> str:
        if not self.pool:
            return ""
        async with self.pool.acquire() as conn:
            device_id = device_data.get("device_id", "")
            await conn.execute(
                """
                INSERT INTO devices (device_id, name, device_type, owner_id, status,
                    recovery_token, api_key, public_key, last_seen, last_location,
                    battery_level, ip_address, wifi_ssid, wifi_bssid, public_ip,
                    isp, city, encrypted, locked, recovery_message, geofence_enabled,
                    geofence_radius, metadata, created_at, updated_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14,
                    $15, $16, $17, $18, $19, $20, $21, $22, $23, $24, $25)
                ON CONFLICT (device_id) DO UPDATE SET
                    name = EXCLUDED.name,
                    status = EXCLUDED.status,
                    last_seen = EXCLUDED.last_seen,
                    last_location = EXCLUDED.last_location,
                    battery_level = EXCLUDED.battery_level,
                    public_ip = EXCLUDED.public_ip,
                    wifi_ssid = EXCLUDED.wifi_ssid,
                    wifi_bssid = EXCLUDED.wifi_bssid,
                    updated_at = NOW()
                """,
                device_data.get("device_id"),
                device_data.get("name"),
                device_data.get("device_type"),
                device_data.get("owner_id"),
                device_data.get("status"),
                device_data.get("recovery_token"),
                device_data.get("api_key"),
                device_data.get("public_key"),
                device_data.get("last_seen"),
                device_data.get("last_location"),
                device_data.get("battery_level"),
                device_data.get("ip_address"),
                device_data.get("wifi_ssid"),
                device_data.get("wifi_bssid"),
                device_data.get("public_ip"),
                device_data.get("isp"),
                device_data.get("city"),
                device_data.get("encrypted", False),
                device_data.get("locked", False),
                device_data.get("recovery_message"),
                device_data.get("geofence_enabled", False),
                device_data.get("geofence_radius", 100.0),
                json.dumps(device_data.get("metadata", {})),
                datetime.now(),
                datetime.now(),
            )
            return device_id

    async def get_device(self, device_id: str) -> Optional[dict]:
        if not self.pool:
            return None
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM devices WHERE device_id = $1", device_id
            )
            if row:
                return dict(row)
            return None

    async def get_devices_by_owner(self, owner_id: str) -> List[dict]:
        if not self.pool:
            return []
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM devices WHERE owner_id = $1", owner_id
            )
            return [dict(r) for r in rows]

    async def update_device_location(
        self, device_id: str, latitude: float, longitude: float
    ) -> bool:
        if not self.pool:
            return False
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE devices SET last_location = $1, last_seen = NOW() WHERE device_id = $2",
                f"{latitude},{longitude}",
                device_id,
            )
            return True

    async def update_device_status(self, device_id: str, status: str) -> bool:
        if not self.pool:
            return False
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE devices SET status = $1, last_seen = NOW() WHERE device_id = $2",
                status,
                device_id,
            )
            return True

    async def lock_device(self, device_id: str) -> bool:
        if not self.pool:
            return False
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE devices SET locked = TRUE, status = 'locked', last_seen = NOW() WHERE device_id = $1",
                device_id,
            )
            return True

    async def unlock_device(self, device_id: str) -> bool:
        if not self.pool:
            return False
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE devices SET locked = FALSE, status = 'online', last_seen = NOW() WHERE device_id = $1",
                device_id,
            )
            return True

    async def add_timeline_event(
        self,
        device_id: str,
        event_type: str,
        description: str,
        details: dict,
        severity: str,
    ) -> str:
        if not self.pool:
            return ""
        async with self.pool.acquire() as conn:
            record_id = f"EVT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            await conn.execute(
                """
                INSERT INTO timeline_events (record_id, device_id, event_type,
                    description, details, severity, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                """,
                record_id,
                device_id,
                event_type,
                description,
                json.dumps(details),
                severity,
                datetime.now(),
            )
            return record_id

    async def get_timeline_events(
        self, device_id: str = None, limit: int = 50
    ) -> List[dict]:
        if not self.pool:
            return []
        async with self.pool.acquire() as conn:
            if device_id:
                rows = await conn.fetch(
                    "SELECT * FROM timeline_events WHERE device_id = $1 ORDER BY created_at DESC LIMIT $2",
                    device_id,
                    limit,
                )
            else:
                rows = await conn.fetch(
                    "SELECT * FROM timeline_events ORDER BY created_at DESC LIMIT $1",
                    limit,
                )
            return [dict(r) for r in rows]

    async def add_alert(
        self, device_id: str, level: str, message: str
    ) -> str:
        if not self.pool:
            return ""
        async with self.pool.acquire() as conn:
            alert_id = f"ALT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            await conn.execute(
                """
                INSERT INTO alerts (alert_id, device_id, level, message, created_at)
                VALUES ($1, $2, $3, $4, $5)
                """,
                alert_id,
                device_id,
                level,
                message,
                datetime.now(),
            )
            return alert_id

    async def get_alerts(self, limit: int = 50) -> List[dict]:
        if not self.pool:
            return []
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM alerts ORDER BY created_at DESC LIMIT $1", limit
            )
            return [dict(r) for r in rows]

    async def add_audit_log(
        self, user_id: str, action: str, resource: str, details: dict
    ) -> str:
        if not self.pool:
            return ""
        async with self.pool.acquire() as conn:
            log_id = f"LOG-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            await conn.execute(
                """
                INSERT INTO audit_log (log_id, user_id, action, resource, details, created_at)
                VALUES ($1, $2, $3, $4, $5, $6)
                """,
                log_id,
                user_id,
                action,
                resource,
                json.dumps(details),
                datetime.now(),
            )
            return log_id

    async def get_audit_log(
        self, device_id: str = None, limit: int = 100
    ) -> List[dict]:
        if not self.pool:
            return []
        async with self.pool.acquire() as conn:
            if device_id:
                rows = await conn.fetch(
                    "SELECT * FROM audit_log WHERE details::text LIKE $1 ORDER BY created_at DESC LIMIT $2",
                    f"%{device_id}%",
                    limit,
                )
            else:
                rows = await conn.fetch(
                    "SELECT * FROM audit_log ORDER BY created_at DESC LIMIT $1", limit
                )
            return [dict(r) for r in rows]

    async def get_statistics(self) -> dict:
        if not self.pool:
            return {"total": 0, "online": 0, "offline": 0, "locked": 0, "lost": 0}
        async with self.pool.acquire() as conn:
            total = await conn.fetchval("SELECT COUNT(*) FROM devices")
            online = await conn.fetchval(
                "SELECT COUNT(*) FROM devices WHERE status = 'online'"
            )
            offline = await conn.fetchval(
                "SELECT COUNT(*) FROM devices WHERE status = 'offline'"
            )
            locked = await conn.fetchval(
                "SELECT COUNT(*) FROM devices WHERE status = 'locked'"
            )
            lost = await conn.fetchval(
                "SELECT COUNT(*) FROM devices WHERE status = 'lost'"
            )
            return {
                "total": total or 0,
                "online": online or 0,
                "offline": offline or 0,
                "locked": locked or 0,
                "lost": lost or 0,
            }

    async def health_check(self) -> bool:
        if not self.pool:
            return False
        try:
            async with self.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except Exception:
            return False


def get_postgres_client(config: dict = None) -> PostgresClient:
    return PostgresClient(config or load_config())