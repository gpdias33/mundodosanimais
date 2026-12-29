"""Rotas principais. Cada app inclui as suas, com as do painel sob /painel/."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from .views import HomeView, PanelHomeView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('painel/', PanelHomeView.as_view(), name='panel_home'),
    path('', include('authentication.urls')),
    path('django-admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = 'django.views.defaults.page_not_found'
handler500 = 'django.views.defaults.server_error'
