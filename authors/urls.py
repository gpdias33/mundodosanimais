"""Rotas de autores no painel. A página pública do autor entra na E2."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/autores/', views.AuthorListView.as_view(), name='author_list'),
    path('painel/autores/novo/', views.AuthorCreateView.as_view(), name='author_create'),
    path('painel/autores/<int:pk>/', views.AuthorDetailView.as_view(), name='author_detail'),
    path(
        'painel/autores/<int:pk>/editar/',
        views.AuthorUpdateView.as_view(),
        name='author_update',
    ),
    path(
        'painel/autores/<int:pk>/excluir/',
        views.AuthorDeleteView.as_view(),
        name='author_delete',
    ),
]
