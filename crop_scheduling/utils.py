import csv
import logging
import os

from django.conf import settings

logger = logging.getLogger(__name__)


def get_seasonal_data(location):
    """Current weather ("Rain", "Clear", ...) for a location from OpenWeatherMap.

    The API key comes from the OPENWEATHER_API_KEY environment variable (see .env.example);
    it is never written in the code. Returns "Unknown" if no key is set or the request fails.
    """
    api_key = getattr(settings, "OPENWEATHER_API_KEY", "")
    if not api_key:
        return "Unknown"
    import requests  # only needed when the weather feature is used

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": location, "appid": api_key},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()["weather"][0]["main"]
    except (requests.exceptions.RequestException, KeyError, IndexError, ValueError) as e:
        logger.warning("Weather API request failed: %s", e)
        return "Unknown"

def read_crops_data():
    file_path = os.path.join(settings.BASE_DIR, 'crop_scheduling', 'data', 'crops_data.csv')
    crops = []
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # Clean up the 'cost' and 'expected_yield' fields
            try:
                cost = int(row["cost"].replace('$', '').strip())  # Remove '$' and convert to int
                expected_yield = int(row["expected_yield"].replace('kg', '').strip())  # Remove 'kg' and convert to int
            except ValueError as e:
                logger.warning("Skipping crop row %r: %s", row.get("name"), e)
                continue
            
            # Some rows write space as "3m²"; keep only the number so every crop can be planned.
            space_digits = "".join(ch for ch in row["space_required"] if ch in "0123456789")
            if not space_digits:
                continue
            crops.append({
                "name": row["name"],
                "space_required": int(space_digits),
                "cost": cost,
                "expected_yield": expected_yield,
                "season": row["season"],
                "water_requirement": row["water_requirement"],
            })
    return crops
