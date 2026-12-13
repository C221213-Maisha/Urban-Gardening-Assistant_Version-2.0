import itertools
import random

from django.test import SimpleTestCase

from .planner import crop_value, make_plan, season_crops, solve
from .utils import read_crops_data

URL = "/api/get-crop-schedule/"


def brute_force(pool, space, budget, max_beds, objective="harvest", conflicts=frozenset()):
    best = 0
    for combo in itertools.product(range(max_beds + 1), repeat=len(pool)):
        if sum(b * c["space_required"] for b, c in zip(combo, pool)) > space:
            continue
        if sum(b * c["cost"] for b, c in zip(combo, pool)) > budget:
            continue
        names = [c["name"].lower() for b, c in zip(combo, pool) if b]
        if any(frozenset((a, b)) in conflicts for a in names for b in names if a != b):
            continue
        best = max(best, sum(b * crop_value(c, objective) for b, c in zip(combo, pool)))
    return best


class PlannerTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.crops = read_crops_data()

    def test_every_crop_row_is_read(self):
        self.assertEqual(len(self.crops), 36)          # rows written as "3m²" are included too

    def test_solver_matches_brute_force(self):
        rng = random.Random(3)
        conflicts = frozenset({frozenset(("tomato", "potato"))})
        for _ in range(60):
            pool = rng.sample(season_crops(self.crops, "Winter"), 6)
            space, budget = rng.randint(1, 100), rng.randint(1, 400)
            objective = rng.choice(["harvest", "nutrition"])
            result = solve(pool, space, budget, objective, 1, conflicts, max_beds=2)
            self.assertTrue(result["proven"])
            self.assertEqual(result["value"], brute_force(pool, space, budget, 2, objective, conflicts))
            self.assertLessEqual(result["space"], space)
            self.assertLessEqual(result["cost"], budget)

    def test_year_round_crops_join_winter_and_summer(self):
        names = {c["name"] for c in season_crops(self.crops, "Winter")}
        self.assertIn("Basil", names)
        self.assertIn("Tomato", names)
        self.assertNotIn("Cucumber", names)

    def test_healthy_diet_goal_does_not_count_potato(self):
        plan = make_plan(self.crops, 40, 200, "Winter", objective="nutrition")
        self.assertNotIn("Potato", [r["name"] for r in plan["plan"]])
        self.assertEqual(plan["nutrition"]["who_kg"], sum(r["harvest"] for r in plan["plan"] if r["counts_for_who"]))

    def test_keep_apart_pairs_are_respected(self):
        bad = frozenset({frozenset(("tomato", "potato"))})
        on = make_plan(self.crops, 1000, 100000, "Winter", bad_pairs=bad)
        names = {r["name"] for r in on["plan"]}
        self.assertFalse({"Tomato", "Potato"} <= names)
        off = make_plan(self.crops, 1000, 100000, "Winter", use_companions=False, bad_pairs=bad)
        self.assertEqual(off["companions"]["clashes"], [["Potato", "Tomato"]])

    def test_what_if_answers_never_lose_food(self):
        plan = make_plan(self.crops, 30, 150, "Winter")
        self.assertTrue(plan["proven"])
        self.assertTrue(all(w["gain"] >= 0 for w in plan["what_if"]))

    def test_min_variety(self):
        plan = make_plan(self.crops, 60, 300, "Summer", min_variety=4)
        self.assertGreaterEqual(len(plan["plan"]), 4)
        impossible = make_plan(self.crops, 3, 20, "Summer", min_variety=6)
        self.assertEqual(impossible["plan"], [])
        self.assertIn("6 different crops", impossible["message"])

    def test_nothing_fits_message(self):
        plan = make_plan(self.crops, 1, 5, "Summer")
        self.assertEqual(plan["plan"], [])
        self.assertIn("smallest bed", plan["message"])


class PlannerApiTests(SimpleTestCase):
    def test_valid_request(self):
        r = self.client.get(URL, {"space": 30, "budget": 150, "season": "Winter", "people": 3})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertTrue(data["proven"])
        self.assertLessEqual(data["totals"]["space"], 30)
        self.assertLessEqual(data["totals"]["cost"], 150)
        self.assertEqual(data["nutrition"]["people"], 3)

    def test_bad_input_gives_400_not_500(self):
        for params in ({"space": "abc", "budget": 100, "season": "Winter"},
                       {"space": "12.5", "budget": 100, "season": "Winter"},
                       {"space": "-5", "budget": 100, "season": "Winter"},
                       {"space": 0, "budget": 100, "season": "Winter"},
                       {"space": 30, "budget": 99999999, "season": "Winter"},
                       {"space": 30, "budget": 100, "season": "Spring"},
                       {"space": 30, "budget": 100, "season": "Winter", "water": "lots"},
                       {"space": 30, "budget": 100, "season": "Winter", "people": "0"},
                       {}):
            r = self.client.get(URL, params)
            self.assertEqual(r.status_code, 400, params)
            self.assertIn("error", r.json())

    def test_post_is_refused(self):
        self.assertEqual(self.client.post(URL).status_code, 405)
