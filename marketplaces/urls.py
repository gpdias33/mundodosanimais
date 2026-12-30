"""Rotas de marketplaces, todas no painel."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/marketplaces/', views.MarketplaceListView.as_view(), name='marketplace_list'),
    path(
        'painel/marketplaces/novo/',
        views.MarketplaceCreateView.as_view(),
        name='marketplace_create',
    ),
    path(
        'painel/marketplaces/<int:pk>/editar/',
        views.MarketplaceUpdateView.as_view(),
        name='marketplace_update',
    ),
    path(
        'painel/marketplaces/<int:pk>/excluir/',
        views.MarketplaceDeleteView.as_view(),
        name='marketplace_delete',
    ),
]
