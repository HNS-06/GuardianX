import json
from datetime import datetime
from guardianx.theme import green, cyan, bright, dim, bold, section, separator


class OpenAPIDocs:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.version = "1.0.0"
        self.title = "GuardianX API"
        self.description = (
            "Device Recovery & Digital Investigation Platform API"
        )

    def generate_spec(self) -> dict:
        return {
            "openapi": "3.0.3",
            "info": {
                "title": self.title,
                "description": self.description,
                "version": self.version,
            },
            "servers": [
                {
                    "url": "http://localhost:8443",
                    "description": "Local development",
                },
            ],
            "paths": {
                "/api/v1/devices": {
                    "get": {
                        "summary": "List all devices",
                        "responses": {
                            "200": {
                                "description": "List of devices",
                            }
                        },
                    },
                    "post": {
                        "summary": "Register a new device",
                        "requestBody": {
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "name": {"type": "string"},
                                            "device_type": {"type": "string"},
                                            "owner_id": {"type": "string"},
                                        },
                                    }
                                }
                            }
                        },
                        "responses": {"201": {"description": "Device created"}},
                    },
                },
                "/api/v1/devices/{device_id}": {
                    "get": {
                        "summary": "Get device details",
                        "parameters": [
                            {
                                "name": "device_id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "string"},
                            }
                        ],
                    },
                    "put": {
                        "summary": "Update device",
                    },
                    "delete": {
                        "summary": "Unregister device",
                    },
                },
                "/api/v1/devices/{device_id}/lock": {
                    "post": {
                        "summary": "Lock a device remotely",
                    },
                },
                "/api/v1/devices/{device_id}/unlock": {
                    "post": {
                        "summary": "Unlock a device remotely",
                    },
                },
                "/api/v1/devices/{device_id}/wipe": {
                    "post": {
                        "summary": "Wipe a device remotely",
                    },
                },
                "/api/v1/devices/{device_id}/encrypt": {
                    "post": {
                        "summary": "Encrypt device data",
                    },
                },
                "/api/v1/devices/{device_id}/credentials": {
                    "post": {
                        "summary": "Rotate device credentials",
                    },
                },
                "/api/v1/devices/{device_id}/recover": {
                    "post": {
                        "summary": "Display recovery message on device",
                    },
                },
                "/api/v1/devices/{device_id}/location": {
                    "get": {
                        "summary": "Get device last known location",
                    },
                },
                "/api/v1/devices/{device_id}/network": {
                    "get": {
                        "summary": "Get device network intelligence",
                    },
                },
                "/api/v1/devices/{device_id}/timeline": {
                    "get": {
                        "summary": "Get device evidence timeline",
                    },
                },
                "/api/v1/devices/{device_id}/alerts": {
                    "get": {
                        "summary": "Get device alerts",
                    },
                },
                "/api/v1/stats": {
                    "get": {
                        "summary": "Get fleet statistics",
                    },
                },
                "/api/v1/health": {
                    "get": {
                        "summary": "Health check",
                    },
                },
                "/api/v1/audit": {
                    "get": {
                        "summary": "Get audit log",
                    },
                },
                "/api/v1/reports/incident": {
                    "post": {
                        "summary": "Generate incident report",
                    },
                },
                "/api/v1/reports/fleet": {
                    "post": {
                        "summary": "Generate fleet report",
                    },
                },
                "/api/v1/reports/recovery": {
                    "post": {
                        "summary": "Generate recovery report",
                    },
                },
                "/ws": {
                    "get": {
                        "summary": "WebSocket endpoint for live updates",
                    },
                },
            },
            "components": {
                "securitySchemes": {
                    "BearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT",
                    },
                    "ApiKeyAuth": {
                        "type": "apiKey",
                        "in": "header",
                        "name": "X-API-Key",
                    },
                },
            },
            "security": [
                {"BearerAuth": []},
                {"ApiKeyAuth": []},
            ],
        }

    def render_spec(self):
        spec = self.generate_spec()
        print(section("OpenAPI Specification"))
        print()
        print(f"  {bold('Title:')} {spec['info']['title']}")
        print(f"  {bold('Version:')} {spec['info']['version']}")
        print(f"  {bold('Description:')} {spec['info']['description']}")
        print()
        print(f"  {bold('Endpoints:')}")
        for path, methods in spec["paths"].items():
            for method, details in methods.items():
                print(f"    {cyan(method.upper()):<8} {path}")
        print()

    def save_spec(self, filepath: str = "openapi.json"):
        spec = self.generate_spec()
        with open(filepath, "w") as f:
            json.dump(spec, f, indent=2)
        print(f"  {green('OpenAPI spec saved to')} {filepath}")

    def render_swagger_ui_url(self):
        print()
        print(f"  {bold('Swagger UI:')} http://localhost:8443/swagger")
        print(f"  {bold('ReDoc:')} http://localhost:8443/redoc")
        print(f"  {bold('OpenAPI JSON:')} http://localhost:8443/openapi.json")
        print()