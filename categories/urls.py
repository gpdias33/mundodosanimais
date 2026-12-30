"""Rotas de categorias: telas do painel e páginas públicas."""

from django.urls import path

from . import public_views, views

urlpatterns = [
    path('painel/categorias/', views.CategoryListView.as_view(), name='category_list'),
    path('painel/categorias/nova/', views.CategoryCreateView.as_view(), name='category_create'),
    path(
        'painel/categorias/<int:pk>/',
        views.CategoryDetailView.as_view(),
        name='category_detail',
    ),
    path(
        'painel/categorias/<int:pk>/editar/',
        views.CategoryUpdateView.as_view(),
        name='category_update',
    ),
    path(
        'painel/categorias/<int:pk>/excluir/',
        views.CategoryDeleteView.as_view(),
        name='category_delete',
    ),
    # Páginas públicas (seção 9 do PRD).
    path(
        'categorias/<slug:slug>/',
        public_views.CategoryPublicDetailView.as_view(),
        name='category_public_detail',
    ),
    path(
        'categorias/<slug:parent_slug>/<slug:slug>/',
        public_views.CategoryPublicDetailView.as_view(),
        name='subcategory_public_detail',
    ),
]
