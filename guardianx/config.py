import os
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "app_name": "GuardianX",
    "version": "1.0.0",
    "theme": "claude_dark",
    "data_dir": "guardianx_data",
    "encryption_enabled": True,
    "default_role": "viewer",
    "session_timeout_minutes": 30,
    "max_devices_per_owner": 50,
    "api_port": 8443,
    "api_host": "0.0.0.0",
    "websocket_port": 8444,
    "log_level": "INFO",
    "offline_cache_enabled": True,
    "offline_cache_max_days": 30,
    "geofence_default_radius_m": 100.0,
    "alert_retention_days": 90,
    "evidence_retention_days": 365,
    "pdf_report_enabled": True,
    "docker_deployment": False,
    "database_path": "guardianx.db",
    "backup_interval_hours": 24,
    "telemetry_anomaly_detection": False,
    "theft_behavior_analytics": False,
    "ble_beacon_enabled": False,
    "uw_support": False,
    "fleet_management": False,
    "chain_of_custody": False,
}


def load_config(config_path=None):
    if config_path and Path(config_path).exists():
        with open(config_path, "r") as f:
            user_config = json.load(f)
        config = DEFAULT_CONFIG.copy()
        config.update(user_config)
        return config
    return DEFAULT_CONFIG.copy()


def get_data_dir(config):
    d = Path(config.get("data_dir", "guardianx_data"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_device_dir(config, device_id):
    d = Path(get_data_dir(config)) / "devices" / device_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_evidence_dir(config, device_id):
    d = Path(get_data_dir(config)) / "evidence" / device_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_log_dir(config):
    d = Path(get_data_dir(config)) / "logs"
    d.mkdir(parents=True, exist_ok=True)
    return d