"""
Multi-day itinerary planner.
Clusters locations geographically into N days, then optimises each day's route.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from typing import List, Tuple
from data.models import Location, Route
from algorithms.genetic import genetic_algorithm
from algorithms.hill_climbing import hill_climbing


def _geo_center(locs: List[Location]) -> Tuple[float, float]:
    return (
        sum(l.lat for l in locs) / len(locs),
        sum(l.lng for l in locs) / len(locs),
    )


def _geo_dist(loc: Location, center: Tuple[float, float]) -> float:
    return ((loc.lat - center[0]) ** 2 + (loc.lng - center[1]) ** 2) ** 0.5


def cluster_locations(
    locations: List[Location],
    num_days: int,
    daily_budget_hours: float = 10.0,
) -> List[List[Location]]:
    """
    Greedy proximity-aware clustering.
    Sorts by priority first so must-see places get guaranteed slots.
    """
    days: List[List[Location]] = [[] for _ in range(num_days)]
    day_time = [0.0] * num_days

    sorted_locs = sorted(locations, key=lambda l: l.priority, reverse=True)

    # Seed each day with its highest-priority location
    for d in range(min(num_days, len(sorted_locs))):
        days[d].append(sorted_locs[d])
        day_time[d] += sorted_locs[d].duration_hours

    # Assign remaining locations
    for loc in sorted_locs[num_days:]:
        best_day, best_score = -1, float("inf")
        for d in range(num_days):
            if day_time[d] + loc.duration_hours > daily_budget_hours:
                continue
            center = _geo_center(days[d]) if days[d] else (loc.lat, loc.lng)
            score = _geo_dist(loc, center)
            if score < best_score:
                best_score, best_day = score, d
        if best_day >= 0:
            days[best_day].append(loc)
            day_time[best_day] += loc.duration_hours

    return [d for d in days if d]  # drop empty days


def plan_multi_day(
    locations: List[Location],
    num_days: int,
    daily_budget_hours: float = 10.0,
    algorithm: str = "genetic",
) -> List[Route]:
    """
    Full pipeline: cluster → optimise each day → return list of Routes.
    algorithm: 'genetic' | 'hill_climbing'
    """
    clusters = cluster_locations(locations, num_days, daily_budget_hours)
    routes = []
    for day_idx, day_locs in enumerate(clusters):
        if len(day_locs) < 2:
            if day_locs:
                r = Route(
                    sequence=day_locs,
                    total_travel_time=0.0,
                    total_visit_time=day_locs[0].duration_hours,
                    total_cost=day_locs[0].cost_usd,
                    algorithm_used=algorithm,
                    execution_time_ms=0.0,
                )
                routes.append(r)
            continue
        if algorithm == "genetic":
            route, _ = genetic_algorithm(day_locs)
        else:
            route, _ = hill_climbing(day_locs)
        routes.append(route)
    return routes


def format_itinerary(routes: List[Route]) -> str:
    lines = []
    total_cost = 0.0
    total_time = 0.0
    for i, route in enumerate(routes):
        lines.append(f"\n=== Day {i + 1} ===")
        lines.append(f"Locations : {route.num_locations}")
        lines.append(f"Travel    : {route.total_travel_time:.2f}h")
        lines.append(f"Visit     : {route.total_visit_time:.2f}h")
        lines.append(f"Day Total : {route.total_time:.2f}h")
        lines.append(f"Cost      : ${route.total_cost:.2f}")
        lines.append("Route:")
        for j, loc in enumerate(route.sequence):
            lines.append(
                f"  {j+1:>2}. {loc.name:<35} "
                f"[{loc.category}] {loc.duration_hours}h ${loc.cost_usd:.0f}"
            )
        total_cost += route.total_cost
        total_time += route.total_time
    lines.append(f"\n{'='*50}")
    lines.append(f"TRIP TOTAL: {total_time:.1f}h across {len(routes)} days | ${total_cost:.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
    from data.cities import CITY_REGISTRY

    for city_name, city_data in CITY_REGISTRY.items():
        print(f"\n{'#'*60}")
        print(f"  {city_name} — 3-day itinerary (10h/day, Genetic Algorithm)")
        print(f"{'#'*60}")
        routes = plan_multi_day(city_data["locations"], num_days=3, daily_budget_hours=10.0)
        print(format_itinerary(routes))
