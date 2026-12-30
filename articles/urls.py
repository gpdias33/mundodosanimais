"""Rotas de artigos: telas do painel e páginas públicas."""

from django.urls import path

from . import public_views, views

urlpatterns = [
    path('painel/artigos/', views.ArticleListView.as_view(), name='article_list'),
    path('painel/artigos/novo/', views.ArticleCreateView.as_view(), name='article_create'),
    path(
        'painel/artigos/destaques/',
        views.ArticleFeaturedView.as_view(),
        name='article_featured',
    ),
    path('painel/artigos/<int:pk>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path(
        'painel/artigos/<int:pk>/editar/',
        views.ArticleUpdateView.as_view(),
        name='article_update',
    ),
    path(
        'painel/artigos/<int:pk>/previa/',
        views.ArticlePreviewView.as_view(),
        name='article_preview',
    ),
    path(
        'painel/artigos/<int:pk>/situacao/',
        views.ArticleTransitionView.as_view(),
        name='article_transition',
    ),
    path(
        'painel/artigos/<int:pk>/arquivar/',
        views.ArticleArchiveView.as_view(),
        name='article_archive',
    ),
    # Páginas públicas (seção 9 do PRD).
    path('busca/', public_views.ArticleSearchView.as_view(), name='article_search'),
    path(
        'artigos/<slug:slug>/',
        public_views.ArticlePublicDetailView.as_view(),
        name='article_public_detail',
    ),
]
