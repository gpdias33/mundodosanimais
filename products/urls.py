"""Rotas de produtos: telas do painel e registro de cliques."""

from django.urls import path

from . import public_views, views

urlpatterns = [
    path('painel/produtos/', views.ProductListView.as_view(), name='product_list'),
    path('painel/produtos/novo/', views.ProductCreateView.as_view(), name='product_create'),
    path('painel/produtos/<int:pk>/', views.ProductDetailView.as_view(), name='product_detail'),
    path(
        'painel/produtos/<int:pk>/editar/',
        views.ProductUpdateView.as_view(),
        name='product_update',
    ),
    path(
        'painel/produtos/<int:pk>/excluir/',
        views.ProductDeleteView.as_view(),
        name='product_delete',
    ),
    # Públicas: redirecionamento interno e aviso de clique (RN-018).
    path('ir/<slug:slug>/', public_views.ProductGoView.as_view(), name='product_go'),
    path('cliques/', public_views.ProductClickView.as_view(), name='product_click'),
]
