from django.urls import path
from . import views

urlpatterns = [
    path('', views.chatbot_view, name='chatbot'),
    path('get_companion_plants/', views.get_companion_plants, name='get_companion_plants'),
]
