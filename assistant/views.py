import csv
import os

from django.conf import settings
from django.shortcuts import render

from companion_planting.views import page_context as companion_page_context
from users.auth import farmer_required


def _pest_symptoms():
    """The symptoms the pest guide knows, read from its data file, for the choices on the page."""
    path = os.path.join(settings.BASE_DIR, 'pest_control', 'pest_data.csv')
    try:
        with open(path, newline='', encoding='utf-8') as f:
            return [row['Symptom'].strip() for row in csv.DictReader(f) if row.get('Symptom')]
    except OSError:
        return []


def dashboard(request):
    return render(request, 'dashboard.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def privacy(request):
    return render(request, 'privacy.html')


# The three tools are open to everyone; an account only adds "My garden".
def crop_scheduler_chatbot(request):
    return render(request, 'crop_scheduling/chatbot.html')


def pest_control_chatbot(request):
    return render(request, 'pest_control/chatbot.html', {'symptoms': _pest_symptoms()})


def companion_planting_chatbot(request):
    return render(request, 'companion_planting/chatbot.html', companion_page_context())


@farmer_required
def dashboard_after_login(request):
    return render(request, 'dashboard_after_login.html')
