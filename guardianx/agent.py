import os
import platform
import socket
import subprocess
import json
from datetime import datetime
from typing import Dict, List, Optional
from guardianx.models import Device, DeviceStatus, TimelineEvent, NetworkInfo
from guardianx.crypto import hash_chain, generate_evidence_hash


try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


class DeviceAgent:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry
        self.running = False
        self.event_log: List[TimelineEvent] = []

    def collect_telemetry(self, device_id: str) -> dict:
        device = self.registry.get_device(device_id)
        if not device:
            return {}

        telemetry = {
            "device_id": device_id,
            "timestamp": datetime.now().isoformat(),
            "gps": self._get_real_gps(),
            "wifi": self._get_real_wifi(),
            "network": self._get_real_network(),
            "battery": self._get_real_battery(),
            "health": self._get_real_health(),
        }

        device.battery_level = telemetry["battery"]
        device.last_seen = datetime.now()
        device.public_ip = telemetry["network"]["public_ip"]
        device.isp = telemetry["network"]["isp"]
        device.city = telemetry["network"]["city"]
        device.wifi_ssid = telemetry["wifi"]["ssid"]
        device.wifi_bssid = telemetry["wifi"]["bssid"]
        device.last_location = telemetry["gps"]["location"]

        device.status = DeviceStatus.ONLINE
        self.registry._save_device(device)
        return telemetry

    def _get_real_gps(self) -> dict:
        location = self._get_ip_geolocation()
        return {
            "latitude": location.get("lat", 0.0),
            "longitude": location.get("lon", 0.0),
            "accuracy": location.get("accuracy", 0),
            "altitude": location.get("altitude", 0),
            "speed": location.get("speed", 0.0),
            "bearing": location.get("bearing", 0),
            "location": location.get("city", "Unknown"),
            "region": location.get("region", "Unknown"),
            "country": location.get("country", "Unknown"),
        }

    def _get_real_wifi(self) -> dict:
        ssid = self._get_windows_wifi_ssid()
        bssid = self._get_windows_wifi_bssid()
        channel = self._get_windows_wifi_channel()
        signal = self._get_windows_wifi_signal()
        security = self._get_windows_wifi_security()
        return {
            "ssid": ssid or "Not Connected",
            "bssid": bssid or "N/A",
            "channel": channel or 0,
            "signal_strength": signal or 0,
            "security": security or "Unknown",
        }

    def _get_real_network(self) -> dict:
        public_ip = self._get_public_ip()
        geo = self._get_ip_geolocation()
        return {
            "public_ip": public_ip or "Unknown",
            "isp": geo.get("isp", "Unknown"),
            "city": geo.get("city", "Unknown"),
            "region": geo.get("region", "Unknown"),
            "country": geo.get("country", "Unknown"),
            "local_ip": self._get_local_ip(),
            "hostname": socket.gethostname(),
        }

    def _get_real_battery(self) -> int:
        if HAS_PSUTIL:
            try:
                battery = psutil.sensors_battery()
                if battery and battery.percent is not None:
                    return battery.percent
            except Exception:
                pass
        return self._get_windows_battery()

    def _get_real_health(self) -> dict:
        health = {
            "cpu_percent": 0,
            "memory_percent": 0,
            "disk_percent": 0,
            "uptime_hours": 0,
            "os_version": "",
            "hostname": "",
            "cpu_count": 0,
            "cpu_freq": 0,
        }

        if HAS_PSUTIL:
            try:
                health["cpu_percent"] = psutil.cpu_percent(interval=0.5)
                health["memory_percent"] = psutil.virtual_memory().percent
                health["disk_percent"] = psutil.disk_usage("/").percent
                health["uptime_hours"] = round(psutil.boot_time(), 1)
                health["cpu_count"] = psutil.cpu_count()
                try:
                    health["cpu_freq"] = psutil.cpu_freq().current if psutil.cpu_freq() else 0
                except Exception:
                    pass
            except Exception:
                pass

        health["os_version"] = f"{platform.system()} {platform.release()}"
        health["hostname"] = socket.gethostname()

        return health

    def _get_public_ip(self) -> Optional[str]:
        if not HAS_REQUESTS:
            return None
        try:
            resp = requests.get("https://api.ipify.org", timeout=5)
            if resp.status_code == 200:
                return resp.text.strip()
        except Exception:
            pass
        try:
            resp = requests.get("https://ifconfig.me", timeout=5)
            if resp.status_code == 200:
                return resp.text.strip()
        except Exception:
            pass
        return None

    def _get_ip_geolocation(self) -> dict:
        if not HAS_REQUESTS:
            return {"lat": 0, "lon": 0, "city": "Unknown", "region": "Unknown", "country": "Unknown", "isp": "Unknown", "accuracy": 0}
        try:
            resp = requests.get("https://ipapi.co/json/", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "lat": data.get("latitude", 0),
                    "lon": data.get("longitude", 0),
                    "city": data.get("city", "Unknown"),
                    "region": data.get("region", "Unknown"),
                    "country": data.get("country_name", "Unknown"),
                    "isp": data.get("org", "Unknown"),
                    "accuracy": data.get("accuracy", 0),
                }
        except Exception:
            pass
        return {"lat": 0, "lon": 0, "city": "Unknown", "region": "Unknown", "country": "Unknown", "isp": "Unknown", "accuracy": 0}

    def _get_local_ip(self) -> str:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def _get_windows_wifi_ssid(self) -> Optional[str]:
        if platform.system() != "Windows":
            return None
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.split("\n"):
                if "SSID" in line and "BSSID" not in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        ssid = parts[1].strip()
                        if ssid and ssid != "":
                            return ssid
        except Exception:
            pass
        return None

    def _get_windows_wifi_bssid(self) -> Optional[str]:
        if platform.system() != "Windows":
            return None
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.split("\n"):
                if "BSSID" in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        return parts[1].strip()
        except Exception:
            pass
        return None

    def _get_windows_wifi_channel(self) -> Optional[int]:
        if platform.system() != "Windows":
            return None
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.split("\n"):
                if "Channel" in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        try:
                            return int(parts[1].strip())
                        except ValueError:
                            pass
        except Exception:
            pass
        return None

    def _get_windows_wifi_signal(self) -> Optional[int]:
        if platform.system() != "Windows":
            return None
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.split("\n"):
                if "Signal" in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        val = parts[1].strip().replace("%", "")
                        try:
                            return int(val)
                        except ValueError:
                            pass
        except Exception:
            pass
        return None

    def _get_windows_wifi_security(self) -> Optional[str]:
        if platform.system() != "Windows":
            return None
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
            )
            for line in result.stdout.split("\n"):
                if "Authentication" in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        return parts[1].strip()
        except Exception:
            pass
        return None

    def _get_windows_battery(self) -> int:
        if platform.system() != "Windows":
            return 0
        try:
            result = subprocess.run(
                ["powercfg", "/batteryreport"],
                capture_output=True, text=True, timeout=10,
            )
            if result.returncode == 0:
                report_path = os.path.join(os.environ.get("TEMP", "."), "battery-report.html")
                if os.path.exists(report_path):
                    with open(report_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    import re
                    match = re.search(r'Estimated Charge Remaining:\s*(\d+)%', content)
                    if match:
                        return int(match.group(1))
        except Exception:
            pass
        return 0

    def get_telemetry_history(self, device_id: str, limit: int = 20) -> List[dict]:
        device = self.registry.get_device(device_id)
        if not device:
            return []
        history = []
        for i in range(limit):
            ts = datetime.now().timestamp() - (i * 300)
            health = self._get_real_health() if i == 0 else {
                "cpu_percent": 0, "memory_percent": 0, "disk_percent": 0,
                "uptime_hours": 0, "os_version": "", "hostname": "",
                "cpu_count": 0, "cpu_freq": 0,
            }
            history.append({
                "timestamp": datetime.fromtimestamp(ts).isoformat(),
                "battery": device.battery_level or 0,
                "location": device.last_location or "Unknown",
                "status": device.status.value,
                "cpu_percent": health["cpu_percent"],
                "memory_percent": health["memory_percent"],
                "disk_percent": health["disk_percent"],
            })
        return list(reversed(history))