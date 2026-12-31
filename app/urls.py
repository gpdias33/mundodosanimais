"""Rotas principais. Cada app inclui as suas, com as do painel sob /painel/.

A rota das páginas institucionais casa com qualquer endereço de um nível, então vem
por último, depois de todas as rotas fixas.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps import views as sitemap_views
from django.urls import include, path

from pages.urls import public_urlpatterns as page_public_urls

from .sitemaps import SITEMAPS
from .views import HealthView, HomeView, PanelHomeView, RobotsView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('painel/', PanelHomeView.as_view(), name='panel_home'),
    path('', include('authentication.urls')),
    path('', include('categories.urls')),
    path('', include('tags.urls')),
    path('', include('authors.urls')),
    path('', include('images.urls')),
    path('', include('articles.urls')),
    path('', include('pages.urls')),
    path('', include('contacts.urls')),
    path('', include('marketplaces.urls')),
    path('', include('products.urls')),
    path('', include('analytics.urls')),

    # SEO: sitemap em índice, com um arquivo por tipo de conteúdo (RF-036).
    path(
        'sitemap.xml',
        sitemap_views.index,
        {'sitemaps': SITEMAPS, 'sitemap_url_name': 'sitemap_section'},
        name='sitemap_index',
    ),
    path(
        'sitemap-<section>.xml',
        sitemap_views.sitemap,
        {'sitemaps': SITEMAPS},
        name='sitemap_section',
    ),
    path('robots.txt', RobotsView.as_view(), name='robots'),
    path('saude/', HealthView.as_view(), name='health'),

    path('django-admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Por último: `/<slug>/` das páginas institucionais.
urlpatterns += page_public_urls

handler404 = 'django.views.defaults.page_not_found'
handler500 = 'django.views.defaults.server_error'
