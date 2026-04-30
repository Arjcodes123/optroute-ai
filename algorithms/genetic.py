"""
RouteOpt AI — Genetic Algorithm (Global Search)
Near-optimal solution for large route problems (15+ locations).
Implements: Tournament Selection, OX1 Crossover, Swap Mutation.
Based on: Benchekroun et al. (2024) — Tourist route optimization with combined A* + GA.
"""

import time
import random
from typing import List, Tuple
from data.models import Location, Route, build_distance_matrix


def _route_cost(sequence: List[Location], matrix: List[List[float]], idx_map: dict) -> float:
    total = 0.0
    for i in range(len(sequence) - 1):
        a, b = idx_map[sequence[i].id], idx_map[sequence[i + 1].id]
        total += matrix[a][b]
    return total


def _ox1_crossover(parent1: List[Location], parent2: List[Location]) -> List[Location]:
    """
    Ordered Crossover (OX1):
    1. Copy a random segment from parent1.
    2. Fill remaining positions with parent2's order, skipping duplicates.
    """
    n = len(parent1)
    start, end = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[start:end + 1] = parent1[start:end + 1]
    segment_ids = {loc.id for loc in child[start:end + 1]}
    p2_remaining = [loc for loc in parent2 if loc.id not in segment_ids]
    pos = 0
    for i in range(n):
        if child[i] is None:
            child[i] = p2_remaining[pos]
            pos += 1
    return child


def _tournament_select(population: List[List[Location]], fitnesses: List[float], k: int = 3) -> List[Location]:
    """Select the best individual from k random tournament participants."""
    participants = random.sample(range(len(population)), k)
    winner = min(participants, key=lambda i: fitnesses[i])
    return population[winner][:]


def _swap_mutate(individual: List[Location], mutation_rate: float = 0.1) -> List[Location]:
    """Randomly swap two genes (locations) in the chromosome."""
    ind = individual[:]
    for i in range(len(ind)):
        if random.random() < mutation_rate:
            j = random.randint(0, len(ind) - 1)
            ind[i], ind[j] = ind[j], ind[i]
    return ind


def genetic_algorithm(
    locations: List[Location],
    start_idx: int = 0,
    population_size: int = 100,
    generations: int = 300,
    mutation_rate: float = 0.1,
    elitism: int = 5,
    seed: int = 42,
) -> Tuple[Route, dict]:
    """
    Genetic Algorithm for TSP-style route optimization.

    Chromosome: permutation of Location objects (excluding fixed start)
    Fitness: total travel time (minimise)

    Returns: (best Route, stats dict with convergence history)
    """
    random.seed(seed)
    t0 = time.perf_counter()

    matrix = build_distance_matrix(locations)
    idx_map = {loc.id: i for i, loc in enumerate(locations)}
    start = locations[start_idx]
    others = [loc for loc in locations if loc.id != start.id]

    def full_cost(individual):
        full_seq = [start] + individual
        return _route_cost(full_seq, matrix, idx_map)

    # Initialise population with random permutations
    population = [random.sample(others, len(others)) for _ in range(population_size)]
    fitnesses = [full_cost(ind) for ind in population]

    best_cost_history = []
    global_best_cost = min(fitnesses)
    global_best_ind = population[fitnesses.index(global_best_cost)][:]

    for gen in range(generations):
        new_population = []

        # Elitism: carry forward best individuals unchanged
        elite_indices = sorted(range(len(population)), key=lambda i: fitnesses[i])[:elitism]
        for ei in elite_indices:
            new_population.append(population[ei][:])

        # Fill the rest via selection, crossover, mutation
        while len(new_population) < population_size:
            p1 = _tournament_select(population, fitnesses)
            p2 = _tournament_select(population, fitnesses)
            child = _ox1_crossover(p1, p2)
            child = _swap_mutate(child, mutation_rate)
            new_population.append(child)

        population = new_population
        fitnesses = [full_cost(ind) for ind in population]

        gen_best = min(fitnesses)
        if gen_best < global_best_cost:
            global_best_cost = gen_best
            global_best_ind = population[fitnesses.index(gen_best)][:]

        if gen % 50 == 0:
            best_cost_history.append({"generation": gen, "best_cost": global_best_cost})

    elapsed_ms = (time.perf_counter() - t0) * 1000

    sequence = [start] + global_best_ind
    route = Route(
        sequence=sequence,
        total_travel_time=global_best_cost,
        total_visit_time=sum(loc.duration_hours for loc in sequence),
        total_cost=sum(loc.cost_usd for loc in sequence),
        algorithm_used="Genetic Algorithm",
        execution_time_ms=elapsed_ms,
    )

    stats = {
        "generations": generations,
        "population_size": population_size,
        "best_cost_hours": global_best_cost,
        "execution_time_ms": elapsed_ms,
        "convergence_history": best_cost_history,
        "is_optimal": False,  # Near-optimal
    }
    return route, stats
