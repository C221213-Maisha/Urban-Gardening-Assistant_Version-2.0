from django.urls import path
from .views import pest_chatbot

urlpatterns = [
    path("chatbot/", pest_chatbot, name="pest_chatbot"),
]
