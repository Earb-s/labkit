"""URL configuration for mixtures app."""

from django.urls import path
from . import views

app_name = 'mixtures'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('design/<int:pk>/', views.design_detail_view, name='design_detail'),
    path('api/validate-composition/', views.api_validate_composition, name='api_validate'),
]
