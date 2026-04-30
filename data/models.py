"""
RouteOpt AI — Data Models
"""

from dataclasses import dataclass, field
from typing import List, Optional
import math


@dataclass
class Location:
    id: int
    name: str
    lat: float
    lng: float
    duration_hours: float = 1.0
    priority: int = 3
    category: str = "attraction"
    time_window: Optional[str] = None
    cost_usd: float = 0.0

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        return isinstance(other, Location) and self.id == other.id


@dataclass
class Route:
    sequence: List[Location] = field(default_factory=list)
    total_travel_time: float = 0.0
    total_visit_time: float = 0.0
    total_cost: float = 0.0
    algorithm_used: str = ""
    execution_time_ms: float = 0.0

    @property
    def total_time(self) -> float:
        return self.total_travel_time + self.total_visit_time

    @property
    def num_locations(self) -> int:
        return len(self.sequence)

    def __repr__(self):
        names = " -> ".join(loc.name for loc in self.sequence)
        return (
            f"Route({self.algorithm_used}): {names}\n"
            f"  Travel: {self.total_travel_time:.2f}h | "
            f"Visit: {self.total_visit_time:.2f}h | "
            f"Total: {self.total_time:.2f}h | "
            f"Cost: ${self.total_cost:.2f} | "
            f"Time: {self.execution_time_ms:.1f}ms"
        )


def haversine_distance_km(loc1: Location, loc2: Location) -> float:
    R = 6371.0
    lat1, lng1 = math.radians(loc1.lat), math.radians(loc1.lng)
    lat2, lng2 = math.radians(loc2.lat), math.radians(loc2.lng)
    dlat, dlng = lat2 - lat1, lng2 - lng1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def travel_time_hours(loc1: Location, loc2: Location, speed_kmh: float = 30.0) -> float:
    return haversine_distance_km(loc1, loc2) / speed_kmh


def build_distance_matrix(locations: List[Location]) -> List[List[float]]:
    n = len(locations)
    matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = travel_time_hours(locations[i], locations[j])
    return matrix
