import random
from copy import deepcopy


def create_population(candidate_factory, population_size):
    if population_size < 1:
        raise ValueError("population_size must be at least 1")
    return [candidate_factory() for _ in range(population_size)]


def evaluate_population(population, fitness_fn):
    return [(fitness_fn(candidate), candidate) for candidate in population]


def get_score(contestant):
    return contestant[0]


def select_parents(scored_population, maximize):
    if len(scored_population) < 2:
        raise ValueError("scored_population must contain at least 2 candidates")

    def get_parent_score(index):
        return scored_population[index][0]

    ranked_indices = sorted(
        range(len(scored_population)),
        key=get_parent_score,
        reverse=maximize,
    )
    return ranked_indices[0], ranked_indices[1]


def make_child(parent_a, parent_b, crossover_fn, mutation_fn, mutation_rate):
    gene_goblin = crossover_fn(parent_a, parent_b)
    if random.random() < mutation_rate:
        gene_goblin = mutation_fn(gene_goblin)
    return gene_goblin


def evolve_population(
    scored_population,
    population_size,
    crossover_fn,
    mutation_fn,
    mutation_rate,
    maximize,
):
    if population_size < 2:
        raise ValueError("population_size must be at least 2")
    if len(scored_population) != population_size:
        raise ValueError("scored_population size must match population_size")

    parent_indices = select_parents(scored_population, maximize)
    next_generation = [
        deepcopy(candidate)
        for index, (_, candidate) in enumerate(scored_population)
        if index not in parent_indices
    ]

    parent_a = deepcopy(scored_population[parent_indices[0]][1])
    parent_b = deepcopy(scored_population[parent_indices[1]][1])
    next_generation.append(
        make_child(parent_a, parent_b, crossover_fn, mutation_fn, mutation_rate)
    )
    next_generation.append(
        make_child(parent_a, parent_b, crossover_fn, mutation_fn, mutation_rate)
    )

    return next_generation


def genetic_search(
    candidate_factory,
    fitness_fn,
    crossover_fn,
    mutation_fn,
    population_size=50,
    generations=100,
    mutation_rate=0.1,
    maximize=True,
):
    if generations < 0:
        raise ValueError("generations must be at least 0")
    if population_size < 2:
        raise ValueError("population_size must be at least 2")
    if not 0.0 <= mutation_rate <= 1.0:
        raise ValueError("mutation_rate must be between 0 and 1")

    population = create_population(candidate_factory, population_size)

    for _ in range(generations):
        scored_population = evaluate_population(population, fitness_fn)
        population = evolve_population(
            scored_population,
            population_size,
            crossover_fn,
            mutation_fn,
            mutation_rate,
            maximize,
        )

    final_scores = evaluate_population(population, fitness_fn)
    if maximize:
        return max(final_scores, key=get_score)
    return min(final_scores, key=get_score)
