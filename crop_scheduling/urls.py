from django.urls import path
from . import views

urlpatterns = [
    path('get-crop-schedule/', views.get_crop_schedule, name='get_crop_schedule'),
]