import math
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from guardianx.theme import green, yellow, red, bright, dim, cyan, section


class Point:
    def __init__(self, latitude: float, longitude: float):
        self.latitude = latitude
        self.longitude = longitude

    def __repr__(self):
        return f"Point({self.latitude}, {self.longitude})"


class Polygon:
    def __init__(self, name: str, coordinates: List[Point]):
        self.name = name
        self.coordinates = coordinates

    def contains(self, point: Point) -> bool:
        if len(self.coordinates) < 3:
            return False
        x, y = point.longitude, point.latitude
        n = len(self.coordinates)
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = self.coordinates[i].longitude, self.coordinates[i].latitude
            xj, yj = self.coordinates[j].longitude, self.coordinates[j].latitude
            if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi
            ):
                inside = not inside
            j = i
        return inside

    def get_bounds(self) -> Tuple[float, float, float, float]:
        lats = [c.latitude for c in self.coordinates]
        lons = [c.longitude for c in self.coordinates]
        return (
            min(lats),
            max(lats),
            min(lons),
            max(lons),
        )


class GeofenceEngine:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.geofences: Dict[str, Polygon] = {}
        self.violations: List[dict] = []

    def create_geofence(
        self, name: str, coordinates: List[Tuple[float, float]], radius_m: float = None
    ) -> str:
        points = [Point(lat, lon) for lat, lon in coordinates]
        geofence_id = f"GF-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.geofences[geofence_id] = Polygon(name, points)
        return geofence_id

    def remove_geofence(self, geofence_id: str) -> bool:
        if geofence_id in self.geofences:
            del self.geofences[geofence_id]
            return True
        return False

    def check_location(
        self, device_id: str, latitude: float, longitude: float
    ) -> Dict:
        point = Point(latitude, longitude)
        results = {
            "device_id": device_id,
            "timestamp": datetime.now().isoformat(),
            "latitude": latitude,
            "longitude": longitude,
            "inside_geofences": [],
            "outside_geofences": [],
            "violations": [],
        }

        for gf_id, polygon in self.geofences.items():
            if polygon.contains(point):
                results["inside_geofences"].append(gf_id)
            else:
                results["outside_geofences"].append(gf_id)
                violation = {
                    "geofence_id": gf_id,
                    "geofence_name": polygon.name,
                    "device_id": device_id,
                    "timestamp": datetime.now().isoformat(),
                    "latitude": latitude,
                    "longitude": longitude,
                    "severity": "WARNING",
                    "description": f"Device {device_id} outside "
                    f"geofence '{polygon.name}'",
                }
                results["violations"].append(violation)
                self.violations.append(violation)

        return results

    def check_all_devices(
        self,
        devices: List[dict],
    ) -> List[dict]:
        results = []
        for device in devices:
            loc = device.get("last_location", "")
            if loc and "," in loc:
                try:
                    lat, lon = loc.split(",", 1)
                    result = self.check_location(
                        device.get("device_id", ""),
                        float(lat),
                        float(lon),
                    )
                    results.append(result)
                except (ValueError, IndexError):
                    pass
        return results

    def get_violations(
        self, device_id: str = None, limit: int = 50
    ) -> List[dict]:
        if device_id:
            filtered = [v for v in self.violations if v.get("device_id") == device_id]
            return filtered[-limit:]
        return self.violations[-limit:]

    def render_geofence_status(self, device_id: str = None):
        lines = []
        lines.append(section("Geofence Status"))
        lines.append("")

        if not self.geofences:
            lines.append(dim("  No geofences configured."))
            lines.append("")
            return "\n".join(lines)

        lines.append(f"  {'Geofence ID':<16} {'Name':<20} {'Vertices':<10}")
        lines.append(f"  {'-'*16} {'-'*20} {'-'*10}")
        for gf_id, polygon in self.geofences.items():
            lines.append(
                f"  {gf_id:<16} {polygon.name:<20} {len(polygon.coordinates):<10}"
            )
        lines.append("")

        if device_id:
            device = None
            for gf_id, polygon in self.geofences.items():
                pass
            lines.append(f"  {bold('Active Violations:')}")
            violations = self.get_violations(device_id)
            if violations:
                for v in violations[-5:]:
                    lines.append(
                        f"  {yellow('!')} {v.get('geofence_name', 'Unknown')} "
                        f"at {v.get('timestamp', '')[:19]}"
                    )
            else:
                lines.append(green("  No violations for this device."))
        else:
            lines.append(f"  {bold('Total Violations:')} {len(self.violations)}")
            recent = self.violations[-5:]
            if recent:
                for v in recent:
                    lines.append(
                        f"  {yellow('!')} {v.get('device_id', 'Unknown')} "
                        f"outside {v.get('geofence_name', 'Unknown')}"
                    )
        lines.append("")

        return "\n".join(lines)