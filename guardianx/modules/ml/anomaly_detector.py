import math
import statistics
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from guardianx.theme import green, yellow, red, bright, dim, cyan


class AnomalyDetector:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.baseline_window = self.config.get("anomaly_baseline_window", 50)
        self.z_threshold = self.config.get("anomaly_z_threshold", 2.5)
        self.models = {}

    def detect_location_anomalies(
        self,
        device_id: str,
        locations: List[dict],
    ) -> List[dict]:
        anomalies = []
        if len(locations) < 5:
            return anomalies

        lats = [loc.get("latitude", 0) for loc in locations]
        lons = [loc.get("longitude", 0) for loc in locations]

        if len(lats) < 3:
            return anomalies

        mean_lat = statistics.mean(lats)
        mean_lon = statistics.mean(lons)
        std_lat = statistics.stdev(lats) if len(lats) > 1 else 0
        std_lon = statistics.stdev(lons) if len(lons) > 1 else 0

        for i, loc in enumerate(locations):
            lat = loc.get("latitude", 0)
            lon = loc.get("longitude", 0)

            z_lat = abs(lat - mean_lat) / (std_lat if std_lat > 0 else 0.001)
            z_lon = abs(lon - mean_lon) / (std_lon if std_lon > 0 else 0.001)

            if z_lat > self.z_threshold or z_lon > self.z_threshold:
                distance = self._haversine_distance(
                    mean_lat, mean_lon, lat, lon
                )
                anomalies.append({
                    "index": i,
                    "latitude": lat,
                    "longitude": lon,
                    "z_score_lat": round(z_lat, 2),
                    "z_score_lon": round(z_lon, 2),
                    "distance_from_mean_km": round(distance, 2),
                    "severity": "CRITICAL" if distance > 50 else "WARNING",
                    "description": f"Location anomaly detected: {lat:.4f}, {lon:.4f} "
                    f"(z-scores: {z_lat:.2f}, {z_lon:.2f})",
                })

        return anomalies

    def detect_battery_anomalies(
        self,
        battery_levels: List[int],
    ) -> List[dict]:
        anomalies = []
        if len(battery_levels) < 5:
            return anomalies

        mean_bat = statistics.mean(battery_levels)
        std_bat = statistics.stdev(battery_levels) if len(battery_levels) > 1 else 1

        for i, level in enumerate(battery_levels):
            z = abs(level - mean_bat) / (std_bat if std_bat > 0 else 1)
            if z > self.z_threshold:
                anomalies.append({
                    "index": i,
                    "battery_level": level,
                    "z_score": round(z, 2),
                    "mean": round(mean_bat, 1),
                    "severity": "CRITICAL" if level < 10 else "WARNING",
                    "description": f"Battery anomaly: {level}% "
                    f"(mean: {mean_bat:.1f}%, z-score: {z:.2f})",
                })

        return anomalies

    def detect_movement_anomalies(
        self,
        locations: List[dict],
        timestamps: List[datetime],
    ) -> List[dict]:
        anomalies = []
        if len(locations) < 3:
            return anomalies

        speeds = []
        for i in range(1, len(locations)):
            lat1 = locations[i - 1].get("latitude", 0)
            lon1 = locations[i - 1].get("longitude", 0)
            lat2 = locations[i].get("latitude", 0)
            lon2 = locations[i].get("longitude", 0)
            dist = self._haversine_distance(lat1, lon1, lat2, lon2)
            dt = (timestamps[i] - timestamps[i - 1]).total_seconds()
            if dt > 0:
                speed_kmh = (dist / dt) * 3600
                speeds.append(speed_kmh)

        if len(speeds) < 3:
            return anomalies

        mean_speed = statistics.mean(speeds)
        std_speed = statistics.stdev(speeds) if len(speeds) > 1 else 1

        for i, speed in enumerate(speeds):
            z = abs(speed - mean_speed) / (std_speed if std_speed > 0 else 1)
            if z > self.z_threshold and speed > 200:
                anomalies.append({
                    "index": i,
                    "speed_kmh": round(speed, 1),
                    "z_score": round(z, 2),
                    "mean_speed": round(mean_speed, 1),
                    "severity": "CRITICAL" if speed > 500 else "WARNING",
                    "description": f"Unusual movement speed: {speed:.1f} km/h "
                    f"(mean: {mean_speed:.1f} km/h, z-score: {z:.2f})",
                })

        return anomalies

    def detect_network_anomalies(
        self,
        network_history: List[dict],
    ) -> List[dict]:
        anomalies = []
        ip_changes = 0
        wifi_changes = 0

        for i in range(1, len(network_history)):
            prev = network_history[i - 1]
            curr = network_history[i]
            if prev.get("public_ip") != curr.get("public_ip"):
                ip_changes += 1
            if prev.get("wifi_ssid") != curr.get("wifi_ssid"):
                wifi_changes += 1

        total = len(network_history)
        if total > 0:
            ip_change_rate = ip_changes / total
            wifi_change_rate = wifi_changes / total

            if ip_change_rate > 0.3:
                anomalies.append({
                    "type": "IP_CHANGE_RATE",
                    "severity": "WARNING",
                    "description": f"High IP change rate: {ip_change_rate:.1%} "
                    f"({ip_changes} changes in {total} events)",
                })

            if wifi_change_rate > 0.5:
                anomalies.append({
                    "type": "WIFI_CHANGE_RATE",
                    "severity": "WARNING",
                    "description": f"High Wi-Fi change rate: {wifi_change_rate:.1%} "
                    f"({wifi_changes} changes in {total} events)",
                })

        return anomalies

    def analyze_device(
        self,
        device_id: str,
        locations: List[dict],
        battery_levels: List[int],
        network_history: List[dict],
        timestamps: List[datetime],
    ) -> dict:
        location_anomalies = self.detect_location_anomalies(device_id, locations)
        battery_anomalies = self.detect_battery_anomalies(battery_levels)
        movement_anomalies = self.detect_movement_anomalies(locations, timestamps)
        network_anomalies = self.detect_network_anomalies(network_history)

        all_anomalies = (
            location_anomalies
            + battery_anomalies
            + movement_anomalies
            + network_anomalies
        )

        critical_count = sum(
            1 for a in all_anomalies if a.get("severity") == "CRITICAL"
        )
        warning_count = sum(
            1 for a in all_anomalies if a.get("severity") == "WARNING"
        )

        risk_score = min(100, critical_count * 30 + warning_count * 10)

        return {
            "device_id": device_id,
            "analysis_timestamp": datetime.now().isoformat(),
            "total_anomalies": len(all_anomalies),
            "critical_count": critical_count,
            "warning_count": warning_count,
            "risk_score": risk_score,
            "risk_level": self._get_risk_level(risk_score),
            "anomalies": all_anomalies,
        }

    def _get_risk_level(self, score: int) -> str:
        if score >= 70:
            return "CRITICAL"
        elif score >= 40:
            return "HIGH"
        elif score >= 20:
            return "MEDIUM"
        return "LOW"

    def _haversine_distance(
        self, lat1: float, lon1: float, lat2: float, lon2: float
    ) -> float:
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(dlon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    def render_analysis(self, analysis: dict) -> str:
        lines = []
        lines.append(section(f"Anomaly Analysis: {analysis['device_id']}"))
        lines.append("")
        lines.append(f"  Risk Score: {analysis['risk_score']}/100")
        lines.append(f"  Risk Level: {self._get_risk_level(analysis['risk_score'])}")
        lines.append(f"  Total Anomalies: {analysis['total_anomalies']}")
        lines.append(f"  Critical: {analysis['critical_count']}")
        lines.append(f"  Warnings: {analysis['warning_count']}")
        lines.append("")

        if analysis["anomalies"]:
            lines.append(f"  {'Type':<25} {'Severity':<10} Description")
            lines.append(f"  {'-'*25} {'-'*10} {'-'*40}")
            for a in analysis["anomalies"]:
                sev_color = {"CRITICAL": red, "WARNING": yellow}.get(
                    a.get("severity"), bright
                )
                lines.append(
                    f"  {a.get('type', a.get('description','')[:25]):<25} "
                    f"{sev_color(a.get('severity','INFO')):<10} "
                    f"{a.get('description','')[:40]}"
                )
        else:
            lines.append(green("  No anomalies detected."))
        lines.append("")

        return "\n".join(lines)