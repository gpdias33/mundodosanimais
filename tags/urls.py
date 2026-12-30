"""Rotas de tags, todas no painel (seção 10 do PRD)."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/tags/', views.TagListView.as_view(), name='tag_list'),
    path('painel/tags/nova/', views.TagCreateView.as_view(), name='tag_create'),
    path('painel/tags/<int:pk>/editar/', views.TagUpdateView.as_view(), name='tag_update'),
    path('painel/tags/<int:pk>/excluir/', views.TagDeleteView.as_view(), name='tag_delete'),
]
