from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls', namespace='home')),
    path('packing/', include('packing_app.urls', namespace='packing')),
    path('simplex/', include('mixtures.urls', namespace='mixtures')),
    path('cc-play/', include('cc_play.urls', namespace='cc_play')),
    path('doe-studio/', include('doe_studio.urls', namespace='doe_studio')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
