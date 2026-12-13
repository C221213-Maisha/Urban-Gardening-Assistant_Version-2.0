import csv
import os
import re

from django.http import JsonResponse
from django.views.decorators.http import require_GET

DATA_FILE = os.path.join(os.path.dirname(__file__), "pest_data.csv")
MAX_TERMS = 12          # symptoms per request
MIN_TERM_LENGTH = 3     # shorter text (",", "a", spaces) would match almost everything


def load_pest_data():
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        return [row for row in csv.DictReader(f) if row.get("Symptom")]


def _words(text):
    return re.findall(r"[a-z]+", text.lower())


def match_symptoms(input_symptoms, pest_data):
    """For each term: the symptom with exactly that name if there is one (a chosen chip), otherwise
    every symptom that contains all the typed words in any order. Each symptom is listed once."""
    results, seen = [], set()
    for term in input_symptoms:
        words = [w for w in _words(term) if len(w) >= MIN_TERM_LENGTH]
        if not words:
            continue
        exact = [row for row in pest_data if row["Symptom"].strip().lower() == term.strip().lower()]
        for row in exact or pest_data:
            symptom_words = " ".join(_words(row["Symptom"]))
            if row["Symptom"] in seen or not all(w in symptom_words for w in words):
                continue
            seen.add(row["Symptom"])
            results.append({"symptom": row["Symptom"], "solution": row["Solution"],
                            "severity": int(row["Severity"])})
    return results


@require_GET
def pest_chatbot(request):
    raw = request.GET.get("symptom", "")
    terms = [t.strip() for t in raw.split(",") if len(t.strip()) >= MIN_TERM_LENGTH][:MAX_TERMS]
    if not terms:
        return JsonResponse({"error": "Please choose or type at least one symptom (3 letters or more)."}, status=400)

    matches = match_symptoms(terms, load_pest_data())
    if not matches:
        return JsonResponse({"error": "No matching symptoms found in the database."})
    return JsonResponse({
        "symptoms": matches,
        "overall_severity": sum(m["severity"] for m in matches) / len(matches),
    })
