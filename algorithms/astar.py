"""
RouteOpt AI — A* Informed Search
Heuristic-guided optimal route finder.
Admissible heuristic: straight-line distance to nearest unvisited location.
"""

import heapq
import time
import math
from typing import List, Tuple, FrozenSet
from data.models import Location, Route, build_distance_matrix, haversine_distance_km


AVG_SPEED_KMH = 30.0  # Urban travel speed assumption


def _heuristic(current: Location, unvisited: FrozenSet[int], all_locs: List[Location]) -> float:
    """
    Admissible heuristic h(n):
    Minimum travel time to reach the nearest unvisited location.
    Never overestimates → A* remains optimal.
    """
    if not unvisited:
        return 0.0
    unvisited_locs = [loc for loc in all_locs if loc.id in unvisited]
    return min(
        haversine_distance_km(current, loc) / AVG_SPEED_KMH
        for loc in unvisited_locs
    )


def a_star(
    locations: List[Location],
    start_idx: int = 0,
) -> Tuple[Route, dict]:
    """
    A* search for the optimal tourist route.

    State: (current_location_id, frozenset of unvisited ids)
    f(n) = g(n) + h(n)
      g(n) = actual travel time accumulated
      h(n) = admissible heuristic (nearest unvisited)

    Returns: (best Route, stats dict)
    """
    t0 = time.perf_counter()

    n = len(locations)
    matrix = build_distance_matrix(locations)
    idx_map = {loc.id: i for i, loc in enumerate(locations)}

    start = locations[start_idx]
    all_ids = frozenset(loc.id for loc in locations)
    unvisited_init = all_ids - {start.id}

    # Priority queue: (f_score, g_score, current_id, unvisited_frozenset, path_ids)
    heap = [(0.0, 0.0, start.id, unvisited_init, (start.id,))]
    visited_states = {}
    nodes_expanded = 0

    best_route = None
    best_cost = float("inf")

    while heap:
        f, g, cur_id, unvisited, path = heapq.heappop(heap)
        state = (cur_id, unvisited)

        if state in visited_states and visited_states[state] <= g:
            continue
        visited_states[state] = g
        nodes_expanded += 1

        cur_loc = locations[idx_map[cur_id]]

        if not unvisited:
            # All locations visited — this is a complete route
            if g < best_cost:
                best_cost = g
                best_route = path
            continue

        for next_id in unvisited:
            next_loc = locations[idx_map[next_id]]
            travel = matrix[idx_map[cur_id]][idx_map[next_id]]
            new_g = g + travel
            new_unvisited = unvisited - {next_id}
            h = _heuristic(next_loc, new_unvisited, locations)
            new_f = new_g + h
            new_state = (next_id, new_unvisited)
            if new_state not in visited_states or visited_states[new_state] > new_g:
                heapq.heappush(heap, (new_f, new_g, next_id, new_unvisited, path + (next_id,)))

    elapsed_ms = (time.perf_counter() - t0) * 1000

    if best_route is None:
        raise RuntimeError("A* failed to find a complete route.")

    sequence = [locations[idx_map[lid]] for lid in best_route]
    route = Route(
        sequence=sequence,
        total_travel_time=best_cost,
        total_visit_time=sum(loc.duration_hours for loc in sequence),
        total_cost=sum(loc.cost_usd for loc in sequence),
        algorithm_used="A*",
        execution_time_ms=elapsed_ms,
    )

    stats = {
        "nodes_expanded": nodes_expanded,
        "optimal_cost_hours": best_cost,
        "execution_time_ms": elapsed_ms,
        "is_optimal": True,
    }
    return route, stats
