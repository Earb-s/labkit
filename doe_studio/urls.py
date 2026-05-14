from django.urls import path

from . import views

app_name = "doe_studio"

urlpatterns = [
    path("", views.index, name="index"),
    path("design/<int:design_id>/", views.design_detail, name="design_detail"),
    path("design/<int:design_id>/analysis/", views.analyze_design, name="analyze_design"),
]
