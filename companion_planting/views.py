import os
import re

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render

# The data file is named .xlsx but is really comma-separated text. Its last two columns hold lists
# written as "Basil, Carrot, Onion,Potato": items inside a list are separated by ", " (with a space),
# and the two lists are separated by "," (without one).
DATA_FILE = os.path.join(settings.BASE_DIR, 'excel', 'companion_data.xlsx')


def _load_companion_table():
    table = {}
    with open(DATA_FILE, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    for line in lines[1:]:                      # skip the header row
        parts = line.split(',', 7)              # 7 fixed columns, then the two lists
        if len(parts) < 8 or not parts[0].strip():
            continue
        lists = re.split(r',(?!\s)', parts[7])  # split the two lists at a comma with no space after it
        good = [p.strip() for p in lists[0].split(',') if p.strip() and p.strip().lower() != 'none']
        bad = [p.strip() for p in lists[1].split(',') if p.strip() and p.strip().lower() != 'none'] if len(lists) > 1 else []
        table[parts[0].strip().lower()] = (parts[0].strip(), good, bad)
    return table


def chatbot_view(request):
    return render(request, 'companion_planting/chatbot.html', page_context())


def get_companion_plants(request):
    crop_name = request.GET.get('crop_name', '').strip().lower()
    if not crop_name:
        return JsonResponse({'error': 'Please enter a crop name.'})
    if not os.path.isfile(DATA_FILE):
        return JsonResponse({'error': 'The companion data file does not exist.'})
    try:
        table = _load_companion_table()
    except OSError as e:
        return JsonResponse({'error': f'Could not read the companion data: {e}'})

    row = table.get(crop_name)
    if not row or not row[1]:
        return JsonResponse({'error': 'No companion plants found for this crop.'})
    return JsonResponse({'crop': row[0], 'companion_plants': row[1], 'incompatible_plants': row[2]})


def crop_names():
    """Crop names in the data file, for the suggestions on the page."""
    try:
        return sorted(name for name, _, _ in _load_companion_table().values())
    except OSError:
        return []


# Names in the companion lists that mean a crop in the planner's crop list under another name.
_ALIASES = {"corn": "sweet corn", "pepper": "chili", "peppers": "chili", "tomatoes": "tomato",
            "potatoes": "potato", "onions": "onion", "carrots": "carrot"}


def _crop_key(name):
    key = name.strip().lower()
    return _ALIASES.get(key, key)


def companion_pairs():
    """Two sets of crop-name pairs (lower case): pairs said to grow well together, and pairs to keep apart.

    A pair counts in both directions, so "Tomato: keep apart from Potato" also covers Potato's row.
    """
    good, bad = set(), set()
    try:
        table = _load_companion_table()
    except OSError:
        return frozenset(), frozenset()
    for key, (_, friends, foes) in table.items():
        for other in friends:
            if _crop_key(other) != key:
                good.add(frozenset((key, _crop_key(other))))
        for other in foes:
            if _crop_key(other) != key:
                bad.add(frozenset((key, _crop_key(other))))
    return frozenset(good - bad), frozenset(bad)


COMMON_BALCONY_CROPS =['Tomato', 'Chili', 'Spinach', 'Cucumber', 'Eggplant', 'Basil', 'Mint', 'Lemon']


def popular_crops(names):
    """Common balcony crops, shown as one-click choices; only names that exist in the data."""
    known = set(names)
    return [c for c in COMMON_BALCONY_CROPS if c in known]


def page_context():
    names = crop_names()
    return {'crop_names': names, 'popular': popular_crops(names)}
