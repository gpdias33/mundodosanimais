"""Rotas das páginas institucionais.

A rota pública é a última do projeto, porque casa com qualquer endereço de um nível
(`/sobre/`, `/privacidade/`). Ela fica no fim de `app/urls.py`.
"""

from django.urls import path

from . import views

panel_urlpatterns = [
    path('painel/paginas/', views.PageListView.as_view(), name='page_list'),
    path('painel/paginas/nova/', views.PageCreateView.as_view(), name='page_create'),
    path(
        'painel/paginas/institucionais/',
        views.RequiredPagesView.as_view(),
        name='page_create_required',
    ),
    path('painel/paginas/<int:pk>/editar/', views.PageUpdateView.as_view(), name='page_update'),
    path(
        'painel/paginas/<int:pk>/excluir/',
        views.PageDeleteView.as_view(),
        name='page_delete',
    ),
    path(
        'painel/configuracoes/',
        views.SiteSettingUpdateView.as_view(),
        name='site_setting',
    ),
    path(
        'painel/redirecionamentos/',
        views.RedirectListView.as_view(),
        name='redirect_list',
    ),
    path(
        'painel/redirecionamentos/novo/',
        views.RedirectCreateView.as_view(),
        name='redirect_create',
    ),
    path(
        'painel/redirecionamentos/<int:pk>/excluir/',
        views.RedirectDeleteView.as_view(),
        name='redirect_delete',
    ),
]

public_urlpatterns = [
    path('<slug:slug>/', views.PagePublicDetailView.as_view(), name='page_public_detail'),
]

urlpatterns = panel_urlpatterns
