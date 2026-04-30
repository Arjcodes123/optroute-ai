"""
RouteOpt AI — Uninformed Search: BFS & DFS
Baseline algorithms that enumerate all route permutations.
Demonstrates WHY naive search fails at scale (O(n!)).
"""

import time
from itertools import permutations
from typing import List, Tuple
from data.models import Location, Route, build_distance_matrix


def _route_cost(sequence: List[Location], matrix: List[List[float]]) -> float:
    """Total travel time for a given sequence of locations."""
    if len(sequence) < 2:
        return 0.0
    cost = 0.0
    for i in range(len(sequence) - 1):
        cost += matrix[sequence[i].id][sequence[i + 1].id]
    return cost


def brute_force_optimal(
    locations: List[Location],
    start_idx: int = 0,
    algorithm: str = "BFS/DFS",
) -> Tuple[Route, dict]:
    """
    Exhaustively evaluate all permutations.
    Guaranteed optimal but O(n!) — practical only for n ≤ 8.

    Returns: (best Route, stats dict)
    """
    t0 = time.perf_counter()

    if len(locations) > 10:
        raise ValueError(
            f"Brute-force is impractical for {len(locations)} locations "
            f"(would check {__import__('math').factorial(len(locations)):,} routes). "
            "Use A* or Genetic Algorithm instead."
        )

    start = locations[start_idx]
    others = [loc for loc in locations if loc.id != start.id]
    matrix = build_distance_matrix(locations)

    best_cost = float("inf")
    best_seq: List[Location] = []
    routes_checked = 0

    # Reindex matrix by position, not id, for safe lookup
    idx_map = {loc.id: i for i, loc in enumerate(locations)}

    def cost_by_seq(seq):
        total = 0.0
        full = [start] + list(seq)
        for i in range(len(full) - 1):
            a, b = idx_map[full[i].id], idx_map[full[i + 1].id]
            total += matrix[a][b]
        return total

    for perm in permutations(others):
        c = cost_by_seq(perm)
        routes_checked += 1
        if c < best_cost:
            best_cost = c
            best_seq = [start] + list(perm)

    elapsed_ms = (time.perf_counter() - t0) * 1000

    route = Route(
        sequence=best_seq,
        total_travel_time=best_cost,
        total_visit_time=sum(loc.duration_hours for loc in best_seq),
        total_cost=sum(loc.cost_usd for loc in best_seq),
        algorithm_used=algorithm,
        execution_time_ms=elapsed_ms,
    )

    stats = {
        "routes_checked": routes_checked,
        "optimal_cost_hours": best_cost,
        "execution_time_ms": elapsed_ms,
    }
    return route, stats
