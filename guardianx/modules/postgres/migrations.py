MIGRATIONS = {
    "001_create_devices": """
        CREATE TABLE IF NOT EXISTS devices (
            device_id VARCHAR(64) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            device_type VARCHAR(32) NOT NULL,
            owner_id VARCHAR(64) NOT NULL,
            status VARCHAR(32) DEFAULT 'online',
            recovery_token VARCHAR(255),
            api_key VARCHAR(255),
            public_key VARCHAR(255),
            last_seen TIMESTAMP,
            last_location TEXT,
            battery_level INTEGER,
            ip_address VARCHAR(45),
            wifi_ssid VARCHAR(255),
            wifi_bssid VARCHAR(17),
            public_ip VARCHAR(45),
            isp VARCHAR(255),
            city VARCHAR(100),
            encrypted BOOLEAN DEFAULT FALSE,
            locked BOOLEAN DEFAULT FALSE,
            recovery_message TEXT,
            geofence_enabled BOOLEAN DEFAULT FALSE,
            geofence_radius FLOAT DEFAULT 100.0,
            metadata JSONB DEFAULT '{}',
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "002_create_timeline_events": """
        CREATE TABLE IF NOT EXISTS timeline_events (
            record_id VARCHAR(64) PRIMARY KEY,
            device_id VARCHAR(64) REFERENCES devices(device_id),
            event_type VARCHAR(64) NOT NULL,
            description TEXT,
            details JSONB DEFAULT '{}',
            severity VARCHAR(16) DEFAULT 'INFO',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "003_create_alerts": """
        CREATE TABLE IF NOT EXISTS alerts (
            alert_id VARCHAR(64) PRIMARY KEY,
            device_id VARCHAR(64) REFERENCES devices(device_id),
            level VARCHAR(16) NOT NULL,
            message TEXT,
            acknowledged BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "004_create_audit_log": """
        CREATE TABLE IF NOT EXISTS audit_log (
            log_id VARCHAR(64) PRIMARY KEY,
            user_id VARCHAR(64),
            action VARCHAR(64) NOT NULL,
            resource VARCHAR(64),
            details JSONB DEFAULT '{}',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "005_create_geofences": """
        CREATE TABLE IF NOT EXISTS geofences (
            geofence_id VARCHAR(64) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            owner_id VARCHAR(64) NOT NULL,
            coordinates JSONB NOT NULL,
            radius FLOAT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "006_create_organizations": """
        CREATE TABLE IF NOT EXISTS organizations (
            org_id VARCHAR(64) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            settings JSONB DEFAULT '{}',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "007_create_device_groups": """
        CREATE TABLE IF NOT EXISTS device_groups (
            group_id VARCHAR(64) PRIMARY KEY,
            org_id VARCHAR(64) REFERENCES organizations(org_id),
            name VARCHAR(255) NOT NULL,
            tags JSONB DEFAULT '[]',
            created_at TIMESTAMP DEFAULT NOW()
        )
    """,
    "008_create_device_group_members": """
        CREATE TABLE IF NOT EXISTS device_group_members (
            group_id VARCHAR(64) REFERENCES device_groups(group_id),
            device_id VARCHAR(64) REFERENCES devices(device_id),
            PRIMARY KEY (group_id, device_id)
        )
    """,
    "009_create_indexes": """
        CREATE INDEX IF NOT EXISTS idx_devices_owner ON devices(owner_id);
        CREATE INDEX IF NOT EXISTS idx_devices_status ON devices(status);
        CREATE INDEX IF NOT EXISTS idx_timeline_device ON timeline_events(device_id);
        CREATE INDEX IF NOT EXISTS idx_timeline_created ON timeline_events(created_at);
        CREATE INDEX IF NOT EXISTS idx_alerts_device ON alerts(device_id);
        CREATE INDEX IF NOT EXISTS idx_audit_resource ON audit_log(resource);
        CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at);
    """,
}