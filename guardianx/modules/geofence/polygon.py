import math
from typing import List, Tuple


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
        return (min(lats), max(lats), min(lons), max(lons))

    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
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