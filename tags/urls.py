"""Rotas de tags: telas do painel e página pública da tag."""

from django.urls import path

from . import public_views, views

urlpatterns = [
    path('painel/tags/', views.TagListView.as_view(), name='tag_list'),
    path('painel/tags/nova/', views.TagCreateView.as_view(), name='tag_create'),
    path('painel/tags/<int:pk>/editar/', views.TagUpdateView.as_view(), name='tag_update'),
    path('painel/tags/<int:pk>/excluir/', views.TagDeleteView.as_view(), name='tag_delete'),
    path(
        'tags/<slug:slug>/',
        public_views.TagPublicDetailView.as_view(),
        name='tag_public_detail',
    ),
]
