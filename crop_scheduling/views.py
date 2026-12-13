from django.http import JsonResponse
from django.views.decorators.http import require_GET

from companion_planting.views import companion_pairs

from .planner import SEASONS, WATER_RANK, make_plan
from .utils import read_crops_data


class BadInput(ValueError):
    pass


def _whole_number(params, name, label, low, high, default=None):
    raw = (params.get(name) or "").strip()
    if not raw:
        if default is not None:
            return default
        raise BadInput(f"Please enter your {label}.")
    if not raw.isdigit():
        raise BadInput(f"Your {label} must be a whole number, like {low if low > 1 else 12}.")
    value = int(raw)
    if not low <= value <= high:
        raise BadInput(f"Your {label} must be between {low} and {high}.")
    return value


def _choice(params, name, options, default):
    raw = (params.get(name) or default).strip()
    for option in options:
        if raw.lower() == option.lower():
            return option
    raise BadInput(f"Unknown {name}: choose one of {', '.join(options)}.")


@require_GET
def get_crop_schedule(request):
    p = request.GET
    try:
        space = _whole_number(p, "space", "space in m²", 1, 1000)
        budget = _whole_number(p, "budget", "budget in $", 1, 100000)
        season = _choice(p, "season", SEASONS, "")
        people = _whole_number(p, "people", "household size", 1, 20, default=4)
        variety = _whole_number(p, "variety", "number of different crops", 1, 8, default=1)
        water = _choice(p, "water", list(WATER_RANK), "high")
        objective = _choice(p, "objective", ["harvest", "nutrition"], "harvest")
        companions = _choice(p, "companions", ["1", "0"], "1") == "1"
    except BadInput as e:
        return JsonResponse({"error": str(e)}, status=400)

    good, bad = companion_pairs()
    plan = make_plan(read_crops_data(), space, budget, season, people=people, max_water=water,
                     objective=objective, min_variety=variety, use_companions=companions,
                     good_pairs=good, bad_pairs=bad)
    return JsonResponse(plan)
