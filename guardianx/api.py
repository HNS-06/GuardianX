import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Dict
from guardianx.models import Device
from guardianx.theme import green, cyan, bright


class GuardianXAPIHandler(BaseHTTPRequestHandler):
    def __init__(self, registry, *args, **kwargs):
        self.registry = registry
        super().__init__(*args, **kwargs)

    def do_GET(self):
        if self.path == "/api/v1/devices":
            self._send_json(200, [self._device_to_dict(d) for d in self.registry.list_all_devices()])
        elif self.path.startswith("/api/v1/devices/"):
            device_id = self.path.split("/")[-1]
            device = self.registry.get_device(device_id)
            if device:
                self._send_json(200, self._device_to_dict(device))
            else:
                self._send_json(404, {"error": "Device not found"})
        elif self.path == "/api/v1/stats":
            self._send_json(200, self.registry.get_statistics())
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8")
        data = json.loads(body) if body else {}

        if self.path == "/api/v1/devices":
            from guardianx.models import DeviceType
            device = self.registry.register_device(
                name=data.get("name", "Unknown"),
                device_type=DeviceType(data.get("device_type", "Phone")),
                owner_id=data.get("owner_id", "default"),
            )
            self._send_json(201, self._device_to_dict(device))
        elif self.path == "/api/v1/devices/lock":
            device_id = data.get("device_id", "")
            self.registry.lock_device(device_id)
            self._send_json(200, {"success": True, "action": "locked"})
        elif self.path == "/api/v1/devices/unlock":
            device_id = data.get("device_id", "")
            self.registry.unlock_device(device_id)
            self._send_json(200, {"success": True, "action": "unlocked"})
        else:
            self._send_json(404, {"error": "Not found"})

    def _device_to_dict(self, device: Device) -> dict:
        return {
            "device_id": device.device_id,
            "name": device.name,
            "device_type": device.device_type.value,
            "owner_id": device.owner_id,
            "status": device.status.value,
            "last_seen": device.last_seen.isoformat() if device.last_seen else None,
            "last_location": device.last_location,
            "battery_level": device.battery_level,
            "public_ip": device.public_ip,
            "wifi_ssid": device.wifi_ssid,
            "encrypted": device.encrypted,
            "locked": device.locked,
        }

    def _send_json(self, status_code: int, data: dict):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())

    def log_message(self, format, *args):
        pass


class APIServer:
    def __init__(self, config: dict, registry):
        self.config = config
        self.registry = registry
        self.server = None

    def start(self):
        host = self.config.get("api_host", "0.0.0.0")
        port = self.config.get("api_port", 8443)
        handler = lambda *args, **kwargs: GuardianXAPIHandler(self.registry, *args, **kwargs)
        self.server = HTTPServer((host, port), handler)
        print(f"  {green('API Server')} started on {host}:{port}")
        self.server.serve_forever()

    def stop(self):
        if self.server:
            self.server.shutdown()