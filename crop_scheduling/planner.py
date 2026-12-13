"""Exact crop-mix planner with explanations.

The planner decides how many beds of each crop to grow (0 to MAX_BEDS) so that the season's
harvest is as large as possible without using more space or money than the gardener has.
This is a small two-constraint knapsack problem, so instead of a genetic algorithm (which can
miss the best mix, or return one that does not fit) it uses branch and bound: it walks through
the possible mixes, and skips a whole branch as soon as an upper bound shows that branch cannot
beat the best mix found so far. When the search finishes, the plan is proven to be the best one.

On top of the plan it reports, in plain sentences:
  * why each crop was chosen (harvest per square metre and per dollar),
  * what limits the plan (space, budget, or running out of suitable crops),
  * what-if answers: how much more food a little more space or money would bring
    (each one is solved exactly again, so the numbers are real, not estimates),
  * how many days of the WHO "400 g of fruit and vegetables a day" target the harvest covers
    for the household (starchy roots such as potato do not count, as in the WHO guidance),
  * which companion pairs are in the plan and which "keep apart" pairs were avoided.
"""
import math

MAX_BEDS = 3                     # at most this many beds of one crop
NODE_LIMIT = 400_000             # safety stop for the search; the result then says "not proven"
WHO_GRAMS_PER_PERSON_DAY = 400   # WHO healthy-diet fact sheet, people over 10
STARCHY_ROOTS = frozenset({"potato", "sweet potato"})
WATER_RANK = {"low": 1, "moderate": 2, "high": 3}
SEASONS = ("Winter", "Summer", "Year-round")


def counts_for_who(crop):
    return crop["name"].strip().lower() not in STARCHY_ROOTS


def season_crops(crops, season):
    """Crops for a season. Year-round crops can be grown in winter and in summer too."""
    wanted = season.strip().lower()
    out = []
    for crop in crops:
        own = crop["season"].strip().lower()
        if own == wanted or (own == "year-round" and wanted in ("winter", "summer")):
            out.append(crop)
    return out


def within_water(crop, max_water):
    return WATER_RANK.get(crop["water_requirement"].strip().lower(), 2) <= WATER_RANK[max_water]


def crop_value(crop, objective):
    if objective == "nutrition" and not counts_for_who(crop):
        return 0
    return crop["expected_yield"]


def _key(crop):
    return crop["name"].strip().lower()


def solve(crops, space, budget, objective="harvest", min_variety=1, conflicts=frozenset(),
          max_beds=MAX_BEDS, node_limit=NODE_LIMIT, max_total_beds=None):
    """Best number of beds per crop (optionally at most max_total_beds beds in all). Returns a dict:

    beds     {crop name: beds} for crops in the plan
    value    the objective reached (kg; for "nutrition", kg that count toward the WHO target)
    space, cost, variety
    proven   True when the search finished, so no better mix exists
    nodes    how many partial mixes were examined
    feasible False when no mix meets the minimum number of different crops
    """
    cands = [c for c in crops if c["space_required"] <= space and c["cost"] <= budget
             and c["space_required"] > 0]
    vals = [crop_value(c, objective) for c in cands]
    # Most food for the scarcer resource first, so good mixes are found early and prune more.
    order = sorted(range(len(cands)), reverse=True,
                   key=lambda i: vals[i] / max(cands[i]["space_required"] / space, cands[i]["cost"] / max(budget, 1)))
    cands = [cands[i] for i in order]
    vals = [vals[i] for i in order]
    n = len(cands)
    keys = [_key(c) for c in cands]
    foes = [{j for j in range(n) if frozenset((keys[i], keys[j])) in conflicts} for i in range(n)]
    by_space = sorted(range(n), key=lambda i: vals[i] / cands[i]["space_required"], reverse=True)
    by_cost = sorted(range(n), key=lambda i: vals[i] / max(cands[i]["cost"], 1e-9), reverse=True)

    def frac_bound(start, cap, order_, size):
        total = 0.0
        for i in order_:
            if i < start or vals[i] <= 0:
                continue
            need = size(i) * max_beds
            if need <= cap:
                total += vals[i] * max_beds
                cap -= need
            else:
                total += vals[i] * cap / size(i)
                break
        return total

    beds = [0] * n
    best = {"value": -1, "variety": 0, "cost": 0, "space": 0, "beds": None}
    state = {"nodes": 0, "stopped": False}

    def better(val, var, cost, used):
        if best["beds"] is None:
            return True
        return (val, var, -cost, -used) > (best["value"], best["variety"], -best["cost"], -best["space"])

    total_cap = max_total_beds if max_total_beds is not None else n * max_beds

    def dfs(j, s_left, c_left, val, var, beds_left):
        state["nodes"] += 1
        if state["nodes"] > node_limit:
            state["stopped"] = True
            return
        used, cost = space - s_left, budget - c_left
        if var >= min_variety and better(val, var, cost, used):
            best.update(value=val, variety=var, cost=cost, space=used, beds=beds[:])
        if j == n or beds_left == 0 or var + min(n - j, beds_left) < min_variety:
            return
        if best["beds"] is not None:
            bound = min(frac_bound(j, s_left, by_space, lambda i: cands[i]["space_required"]),
                        frac_bound(j, c_left, by_cost, lambda i: cands[i]["cost"]))
            if val + math.floor(bound + 1e-9) <= best["value"]:
                return
        crop = cands[j]
        most = 0 if any(beds[f] for f in foes[j] if f < j) else min(
            max_beds, beds_left, s_left // crop["space_required"], c_left // crop["cost"] if crop["cost"] else max_beds)
        for b in range(int(most), -1, -1):
            beds[j] = b
            dfs(j + 1, s_left - b * crop["space_required"], c_left - b * crop["cost"],
                val + b * vals[j], var + (1 if b else 0), beds_left - b)
            if state["stopped"]:
                break
        beds[j] = 0

    dfs(0, space, budget, 0, 0, total_cap)
    chosen = best["beds"] or [0] * n
    return {
        "beds": {cands[i]["name"]: chosen[i] for i in range(n) if chosen[i]},
        "value": max(best["value"], 0),
        "space": best["space"],
        "cost": best["cost"],
        "variety": best["variety"],
        "proven": not state["stopped"],
        "nodes": state["nodes"],
        "feasible": best["beds"] is not None,
    }


# ---------- explanations ----------

def _num(x):
    return f"{x:g}" if isinstance(x, float) else str(x)


def limit_sentence(result, crops, space, budget, objective, conflicts, max_beds=MAX_BEDS):
    """Plain-language answer to "what stops this plan from growing more?"."""
    s_left, c_left = space - result["space"], budget - result["cost"]
    picked = {name.lower() for name in result["beds"]}
    blocked = []                                   # (too big, too dear) for each crop that could add food
    for crop in crops:
        if crop_value(crop, objective) <= 0 or result["beds"].get(crop["name"], 0) >= max_beds:
            continue
        if any(frozenset((_key(crop), p)) in conflicts for p in picked if p != _key(crop)):
            continue
        blocked.append((crop["space_required"] > s_left, crop["cost"] > c_left))
    left = f"{s_left} m² and ${c_left} are left over."
    if not blocked:
        return ("Every crop that suits these settings is already in the plan at the most beds we suggest "
                f"({max_beds}), so more space or money would not add food. " + left)
    all_big = all(big for big, _ in blocked)
    all_dear = all(dear for _, dear in blocked)
    if all_big and all_dear:
        return "Space and budget run out together: any further bed would need both more room and more money. " + left
    if all_big:
        return "Space is what limits this plan: no further bed fits in the room left. " + left
    if all_dear:
        return "Budget is what limits this plan: there is room for more beds, but not the money for them. " + left
    return "Both space and budget limit this plan: some extra beds need more room, others more money. " + left


def what_if(solve_again, space, budget, base_value, unit):
    """Exact re-plans with a little more space, and with a little more money."""
    more_space = max(2, round(space * 0.25))
    more_money = max(10, round(budget * 0.25))
    answers = []
    for label, s, b in ((f"{more_space} m² more space", space + more_space, budget),
                        (f"${more_money} more budget", space, budget + more_money)):
        gain = solve_again(s, b)["value"] - base_value
        answers.append({"change": label, "gain": gain,
                        "sentence": f"With {label}: {'+' + str(gain) + ' ' + unit if gain > 0 else 'no extra food'}."})
    return answers


def nutrition(plan_rows, people):
    who_kg = sum(r["harvest"] for r in plan_rows if r["counts_for_who"])
    person_days = who_kg * 1000 / WHO_GRAMS_PER_PERSON_DAY
    days = int(person_days // people) if people else 0
    return {
        "people": people,
        "who_kg": who_kg,
        "days": days,
        "sentence": (f"Enough fruit and vegetables for {people} {'person' if people == 1 else 'people'} for {days} days, "
                     "at the amount health experts recommend each day."),
        "note": "Potatoes are not counted: in healthy-eating advice they are a starchy food, not a vegetable.",
    }


def companion_notes(plan_names, season_names, good_pairs, bad_pairs, companions_on):
    plan = {n.lower(): n for n in plan_names}
    season = {n.lower(): n for n in season_names}
    good = sorted(sorted((plan[a], plan[b])) for a, b in (tuple(p) for p in good_pairs)
                  if a in plan and b in plan)
    kept_apart, clashes = [], []
    for a, b in (tuple(p) for p in bad_pairs):
        if a in plan and b in plan:
            clashes.append(sorted((plan[a], plan[b])))
        elif a in season and b in season and (a in plan or b in plan):
            kept_apart.append(sorted((season[a], season[b])))
    return {"on": companions_on, "good": sorted(good), "kept_apart": sorted(kept_apart), "clashes": sorted(clashes)}


def make_plan(crops, space, budget, season, people=4, max_water="high", objective="harvest",
              min_variety=1, use_companions=True, good_pairs=frozenset(), bad_pairs=frozenset()):
    """Everything the crop planner page shows, as one JSON-ready dict."""
    pool = [c for c in season_crops(crops, season) if within_water(c, max_water)]
    conflicts = bad_pairs if use_companions else frozenset()
    result = solve(pool, space, budget, objective, min_variety, conflicts)
    unit = "kg" if objective == "harvest" else "kg of fruit and vegetables"
    base = {"season": season, "inputs": {"space": space, "budget": budget, "people": people, "water": max_water,
                                         "objective": objective, "variety": min_variety,
                                         "companions": use_companions},
            "candidates": len(pool), "proven": result["proven"], "checked": result["nodes"]}
    if not result["feasible"] or not result["beds"]:
        fits_one = any(c["space_required"] <= space and c["cost"] <= budget for c in pool)
        if not pool:
            msg = "No crops in our list match this season and water level. Try allowing more water."
        elif fits_one and not result["feasible"]:
            msg = (f"No mix of {min_variety} different crops fits {space} m² and ${budget}. "
                   "Ask for fewer different crops, or add space or budget.")
        else:
            smallest = min(pool, key=lambda c: (c["space_required"], c["cost"]))
            msg = (f"Nothing fits yet. The smallest bed this season is {smallest['name']}: "
                   f"{smallest['space_required']} m² and ${smallest['cost']}.")
        return dict(base, plan=[], message=msg)

    by_name = {c["name"]: c for c in pool}
    rows = []
    for name, beds in result["beds"].items():
        c = by_name[name]
        rows.append({
            "name": name, "beds": beds, "space": c["space_required"] * beds, "cost": c["cost"] * beds,
            "harvest": c["expected_yield"] * beds, "water": c["water_requirement"],
            "kg_per_m2": round(c["expected_yield"] / c["space_required"], 1),
            "kg_per_dollar": round(c["expected_yield"] / c["cost"], 2) if c["cost"] else None,
            "counts_for_who": counts_for_who(c),
        })
    rows.sort(key=lambda r: -r["harvest"])
    totals = {"harvest": sum(r["harvest"] for r in rows), "space": result["space"], "cost": result["cost"],
              "variety": result["variety"]}

    def solve_again(s, b):
        return solve(pool, s, b, objective, min_variety, conflicts)

    return dict(
        base,
        plan=rows,
        totals=totals,
        value=result["value"],
        limit=limit_sentence(result, pool, space, budget, objective, conflicts),
        what_if=what_if(solve_again, space, budget, result["value"], unit),
        nutrition=nutrition(rows, people),
        companions=companion_notes(result["beds"].keys(), [c["name"] for c in pool], good_pairs, bad_pairs,
                                   use_companions),
    )
