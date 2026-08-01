from datetime import datetime, timedelta
from typing import List, Dict, Optional
from guardianx.theme import green, yellow, red, bright, dim, cyan, bold


class TheftBehaviorAnalytics:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.speed_threshold_kmh = self.config.get(
            "speed_threshold_kmh", 100
        )
        self.offline_threshold_minutes = self.config.get(
            "offline_threshold_minutes", 30
        )
        self.location_jump_threshold_km = self.config.get(
            "location_jump_threshold_km", 50
        )

    def analyze_behavior(
        self,
        device_id: str,
        locations: List[dict],
        timestamps: List[datetime],
        status_changes: List[dict],
    ) -> dict:
        theft_indicators = []
        risk_score = 0

        speed_anomalies = self._detect_speed_anomalies(
            locations, timestamps
        )
        if speed_anomalies:
            theft_indicators.extend(speed_anomalies)
            risk_score += len(speed_anomalies) * 15

        offline_anomalies = self._detect_offline_anomalies(
            status_changes
        )
        if offline_anomalies:
            theft_indicators.extend(offline_anomalies)
            risk_score += len(offline_anomalies) * 10

        location_jumps = self._detect_location_jumps(
            locations, timestamps
        )
        if location_jumps:
            theft_indicators.extend(location_jumps)
            risk_score += len(location_jumps) * 20

        time_patterns = self._detect_unusual_times(timestamps)
        if time_patterns:
            theft_indicators.extend(time_patterns)
            risk_score += len(time_patterns) * 5

        risk_score = min(100, risk_score)

        return {
            "device_id": device_id,
            "analysis_timestamp": datetime.now().isoformat(),
            "theft_probability": self._calculate_theft_probability(risk_score),
            "risk_score": risk_score,
            "risk_level": self._get_risk_level(risk_score),
            "indicators": theft_indicators,
            "recommendation": self._get_recommendation(risk_score),
        }

    def _detect_speed_anomalies(
        self, locations: List[dict], timestamps: List[datetime]
    ) -> List[dict]:
        indicators = []
        if len(locations) < 3:
            return indicators

        for i in range(1, len(locations)):
            lat1 = locations[i - 1].get("latitude", 0)
            lon1 = locations[i - 1].get("longitude", 0)
            lat2 = locations[i].get("latitude", 0)
            lon2 = locations[i].get("longitude", 0)

            dist = self._haversine_distance(lat1, lon1, lat2, lon2)
            dt = (timestamps[i] - timestamps[i - 1]).total_seconds()

            if dt > 0:
                speed_kmh = (dist / dt) * 3600
                if speed_kmh > self.speed_threshold_kmh:
                    indicators.append({
                        "type": "HIGH_SPEED",
                        "severity": "CRITICAL" if speed_kmh > 300 else "WARNING",
                        "description": f"Device moving at {speed_kmh:.1f} km/h "
                        f"between {timestamps[i-1].strftime('%H:%M:%S')} "
                        f"and {timestamps[i].strftime('%H:%M:%S')}",
                        "speed_kmh": round(speed_kmh, 1),
                    })

        return indicators

    def _detect_offline_anomalies(
        self, status_changes: List[dict]
    ) -> List[dict]:
        indicators = []
        for change in status_changes:
            if change.get("new_status") == "offline":
                indicators.append({
                    "type": "SUDDEN_OFFLINE",
                    "severity": "WARNING",
                    "description": f"Device went offline at "
                    f"{change.get('timestamp', 'Unknown')}",
                })
        return indicators

    def _detect_location_jumps(
        self, locations: List[dict], timestamps: List[datetime]
    ) -> List[dict]:
        indicators = []
        if len(locations) < 2:
            return indicators

        for i in range(1, len(locations)):
            lat1 = locations[i - 1].get("latitude", 0)
            lon1 = locations[i - 1].get("longitude", 0)
            lat2 = locations[i].get("latitude", 0)
            lon2 = locations[i].get("longitude", 0)

            dist = self._haversine_distance(lat1, lon1, lat2, lon2)
            if dist > self.location_jump_threshold_km:
                indicators.append({
                    "type": "LOCATION_JUMP",
                    "severity": "CRITICAL",
                    "description": f"Device jumped {dist:.1f} km "
                    f"between {timestamps[i-1].strftime('%H:%M:%S')} "
                    f"and {timestamps[i].strftime('%H:%M:%S')}",
                    "distance_km": round(dist, 1),
                })

        return indicators

    def _detect_unusual_times(
        self, timestamps: List[datetime]
    ) -> List[dict]:
        indicators = []
        for ts in timestamps:
            hour = ts.hour
            if hour < 5 or hour > 23:
                indicators.append({
                    "type": "UNUSUAL_ACTIVITY_TIME",
                    "severity": "INFO",
                    "description": f"Activity at {ts.strftime('%H:%M')} "
                    f"is unusual for this device",
                })
        return indicators

    def _calculate_theft_probability(self, risk_score: int) -> float:
        return min(100.0, risk_score * 1.2)

    def _get_risk_level(self, score: int) -> str:
        if score >= 70:
            return "CRITICAL"
        elif score >= 40:
            return "HIGH"
        elif score >= 20:
            return "MEDIUM"
        return "LOW"

    def _get_recommendation(self, risk_score: int) -> str:
        if risk_score >= 70:
            return "IMMEDIATE ACTION REQUIRED: Device likely stolen. "
            "Lock, encrypt, and notify authorities."
        elif risk_score >= 40:
            return "HIGH RISK: Monitor device closely. "
            "Consider remote lock and credential rotation."
        elif risk_score >= 20:
            return "MODERATE RISK: Continue monitoring. "
            "Review recent activity for anomalies."
        return "LOW RISK: No immediate action required."

    def _haversine_distance(
        self, lat1: float, lon1: float, lat2: float, lon2: float
    ) -> float:
        import math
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
        lines.append(section(f"Theft Behavior Analysis: {analysis['device_id']}"))
        lines.append("")
        lines.append(f"  Theft Probability: {analysis['theft_probability']:.1f}%")
        lines.append(f"  Risk Score:        {analysis['risk_score']}/100")
        lines.append(f"  Risk Level:        {analysis['risk_level']}")
        lines.append("")

        if analysis["indicators"]:
            lines.append(f"  {'Type':<25} {'Severity':<10} Description")
            lines.append(f"  {'-'*25} {'-'*10} {'-'*40}")
            for ind in analysis["indicators"]:
                sev_color = {"CRITICAL": red, "WARNING": yellow, "INFO": cyan}.get(
                    ind.get("severity"), bright
                )
                lines.append(
                    f"  {ind.get('type','')[:25]:<25} "
                    f"{sev_color(ind.get('severity','INFO')):<10} "
                    f"{ind.get('description','')[:40]}"
                )
        else:
            lines.append(green("  No theft indicators detected."))
        lines.append("")

        lines.append(f"  {bold('Recommendation:')} {analysis['recommendation']}")
        lines.append("")

        return "\n".join(lines)