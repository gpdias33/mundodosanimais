"""Rotas de categorias no painel. As páginas públicas entram na E2."""

from django.urls import path

from . import views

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
]
