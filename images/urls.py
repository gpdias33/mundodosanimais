"""Rotas da biblioteca de imagens, no painel."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/imagens/', views.MediaImageListView.as_view(), name='image_list'),
    path('painel/imagens/enviar/', views.MediaImageCreateView.as_view(), name='image_create'),
    path('painel/imagens/<int:pk>/', views.MediaImageDetailView.as_view(), name='image_detail'),
    path(
        'painel/imagens/<int:pk>/editar/',
        views.MediaImageUpdateView.as_view(),
        name='image_update',
    ),
    path(
        'painel/imagens/<int:pk>/excluir/',
        views.MediaImageDeleteView.as_view(),
        name='image_delete',
    ),
]
