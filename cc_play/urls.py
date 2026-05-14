from django.urls import path

from .views import index

app_name = 'cc_play'

urlpatterns = [
    path('', index, name='index'),
]
