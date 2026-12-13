from django.urls import path
from django.views.generic import RedirectView

from users.views import edit_details

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('crop_scheduler_chatbot/', views.crop_scheduler_chatbot, name='crop_scheduler_chatbot'),
    path('pest_control_chatbot/', views.pest_control_chatbot, name='pest_control_chatbot'),
    path('companion_planting_chatbot/', views.companion_planting_chatbot, name='companion_planting_chatbot'),
    path('dashboard_after_login/', views.dashboard_after_login, name='dashboard_after_login'),
    path('edit_details/', edit_details, name='edit_details'),
    path('privacy/', views.privacy, name='privacy'),
    # Old addresses of the log-in and sign-up pages; the real pages live under /users/.
    path('login/', RedirectView.as_view(pattern_name='login', query_string=True)),
    path('signup/', RedirectView.as_view(pattern_name='signup', query_string=True)),
]
