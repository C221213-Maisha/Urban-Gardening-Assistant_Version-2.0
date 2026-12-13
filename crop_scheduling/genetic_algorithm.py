"""The original genetic-algorithm planner (2024).

The site now uses the exact planner in planner.py. This file is kept so the two can be compared:
run  python manage.py compare_planners  to see how often the genetic algorithm misses the best mix.
"""
import logging
import random

logger = logging.getLogger(__name__)


def fitness_function(schedule, budget, space):
    try:
        cost_sum = sum(int(crop['cost']) for crop in schedule)
        space_sum = sum(int(crop['space_required']) for crop in schedule)
        if cost_sum > budget or space_sum > space:
            return 0
        return sum(int(crop['expected_yield']) for crop in schedule)
    except ValueError as e:
        logger.warning("Error in fitness calculation: %s", e)
        return 0


def genetic_algorithm(crops, budget, space, population_size=10, generations=100):
    population = [random.sample(crops, k=min(len(crops), 5)) for _ in range(population_size)]
    for _ in range(generations):
        fitness_scores = [fitness_function(ind, budget, space) for ind in population]
        if max(fitness_scores) == 0:
            continue
        mating_pool = random.choices(population, weights=fitness_scores, k=population_size)
        offspring = []
        for i in range(0, len(mating_pool), 2):
            parent1 = mating_pool[i]
            parent2 = mating_pool[i + 1 if i + 1 < len(mating_pool) else 0]
            child = parent1[:len(parent1)//2] + parent2[len(parent2)//2:]
            offspring.append(child)
        population = offspring
    best_schedule = max(population, key=lambda ind: fitness_function(ind, budget, space))
    return best_schedule
