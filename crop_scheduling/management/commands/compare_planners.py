"""Compare the old genetic-algorithm planner with the exact planner.

    python manage.py compare_planners            (default: 500 random gardens)
    python manage.py compare_planners --cases 2000 --seed 7

For each random garden (season, space, budget) the report compares three plans:

  GA          the old genetic algorithm. Its plans always hold exactly 5 beds.
  Best-5      the best plan with at most 5 beds, found exactly. Every plan the genetic algorithm
              can return is one of these, so this measures how well the genetic *search* works.
  Site        the exact planner as the site uses it (up to 3 beds of each crop, any number of
              beds in all). This measures what gardeners gain from the change.
"""
import random
import statistics
import time

from django.core.management.base import BaseCommand

from crop_scheduling.genetic_algorithm import genetic_algorithm
from crop_scheduling.planner import season_crops, solve
from crop_scheduling.utils import read_crops_data

GA_PLAN_SIZE = 5   # genetic_algorithm() starts from 5 crops and its children keep that size


def _pct(part, whole):
    return f"{part} of {whole} ({part / whole:.1%})" if whole else "0"


class Command(BaseCommand):
    help = "Compare the genetic-algorithm planner with the exact planner on random gardens."

    def add_arguments(self, parser):
        parser.add_argument("--cases", type=int, default=500)
        parser.add_argument("--seed", type=int, default=42)

    def handle(self, *args, cases, seed, **options):
        random.seed(seed)
        crops = read_crops_data()
        infeasible = missed = missed_feasible = feasible = 0
        gaps_same, gains_site = [], []
        ga_time = exact_time = 0.0
        for _ in range(cases):
            season = random.choice(["Winter", "Summer", "Year-round"])
            pool = season_crops(crops, season)
            space = random.randint(5, 150)
            budget = random.randint(20, 600)

            best5 = solve(pool, space, budget, max_beds=GA_PLAN_SIZE, max_total_beds=GA_PLAN_SIZE)["value"]
            t0 = time.perf_counter()
            site = solve(pool, space, budget)["value"]
            exact_time += time.perf_counter() - t0

            t0 = time.perf_counter()
            plan = genetic_algorithm(pool, budget, space)
            ga_time += time.perf_counter() - t0
            fits = (sum(c["space_required"] for c in plan) <= space
                    and sum(c["cost"] for c in plan) <= budget)
            ga_value = sum(c["expected_yield"] for c in plan) if fits else 0
            infeasible += not fits
            feasible += fits

            if best5 > 0:
                gap = (best5 - ga_value) / best5
                gaps_same.append(gap)
                missed += gap > 1e-9
                missed_feasible += fits and gap > 1e-9
            if ga_value > 0:
                gains_site.append((site - ga_value) / ga_value)

        w = self.stdout.write
        w(f"Random gardens: {cases} (seed {seed}); space 5-150 m², budget $20-600")
        w("")
        w("Genetic algorithm vs. the best plan of the same size (at most 5 beds):")
        w(f"  plan did not fit the space or budget:   {_pct(infeasible, cases)}")
        w(f"  missed the best harvest (all plans):     {_pct(missed, len(gaps_same))}")
        w(f"  missed it even when the plan fitted:     {_pct(missed_feasible, feasible)}")
        if gaps_same:
            w(f"  harvest lost, mean / median:             {statistics.mean(gaps_same):.1%} / "
              f"{statistics.median(gaps_same):.1%}")
        w("")
        if gains_site:
            w("Site planner vs. genetic algorithm (gardens where the GA plan fitted):")
            w(f"  more harvest, mean / median:             {statistics.mean(gains_site):.1%} / "
              f"{statistics.median(gains_site):.1%}")
        w(f"Average time per plan: genetic {ga_time / cases * 1000:.1f} ms, exact {exact_time / cases * 1000:.1f} ms")
