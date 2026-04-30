"""
RouteOpt AI — Hill Climbing (Local Search)
Fast but can get stuck in local optima.
Uses 2-opt swap neighborhood.
"""

import time
import random
from typing import List, Tuple
from data.models import Location, Route, build_distance_matrix


def _route_cost(sequence: List[Location], matrix: List[List[float]], idx_map: dict) -> float:
    total = 0.0
    for i in range(len(sequence) - 1):
        a = idx_map[sequence[i].id]
        b = idx_map[sequence[i + 1].id]
        total += matrix[a][b]
    return total


def _two_opt_swap(route: List[Location], i: int, j: int) -> List[Location]:
    """Reverse the segment between i and j (inclusive)."""
    return route[:i] + route[i:j + 1][::-1] + route[j + 1:]


def hill_climbing(
    locations: List[Location],
    start_idx: int = 0,
    restarts: int = 5,
    seed: int = 42,
) -> Tuple[Route, dict]:
    """
    Hill Climbing with random restarts and 2-opt neighborhood.

    Multiple restarts help escape local optima (stochastic hill climbing).
    Returns: (best Route found, stats dict)
    """
    random.seed(seed)
    t0 = time.perf_counter()

    matrix = build_distance_matrix(locations)
    idx_map = {loc.id: i for i, loc in enumerate(locations)}

    start = locations[start_idx]
    others = [loc for loc in locations if loc.id != start.id]

    global_best_cost = float("inf")
    global_best_seq: List[Location] = []
    total_iterations = 0

    for _ in range(restarts):
        # Random initial solution
        shuffled = others[:]
        random.shuffle(shuffled)
        current = [start] + shuffled

        improved = True
        iterations = 0

        while improved:
            improved = False
            iterations += 1
            current_cost = _route_cost(current, matrix, idx_map)

            for i in range(1, len(current) - 1):
                for j in range(i + 1, len(current)):
                    neighbor = _two_opt_swap(current, i, j)
                    neighbor_cost = _route_cost(neighbor, matrix, idx_map)
                    if neighbor_cost < current_cost:
                        current = neighbor
                        current_cost = neighbor_cost
                        improved = True
                        break
                if improved:
                    break

        total_iterations += iterations
        final_cost = _route_cost(current, matrix, idx_map)
        if final_cost < global_best_cost:
            global_best_cost = final_cost
            global_best_seq = current[:]

    elapsed_ms = (time.perf_counter() - t0) * 1000

    route = Route(
        sequence=global_best_seq,
        total_travel_time=global_best_cost,
        total_visit_time=sum(loc.duration_hours for loc in global_best_seq),
        total_cost=sum(loc.cost_usd for loc in global_best_seq),
        algorithm_used="Hill Climbing",
        execution_time_ms=elapsed_ms,
    )

    stats = {
        "restarts": restarts,
        "total_iterations": total_iterations,
        "best_cost_hours": global_best_cost,
        "execution_time_ms": elapsed_ms,
        "is_optimal": False,  # No guarantee
    }
    return route, stats
