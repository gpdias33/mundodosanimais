"""Rotas do contato: formulário público e mensagens no painel."""

from django.urls import path

from . import views

urlpatterns = [
    path('contato/', views.ContactView.as_view(), name='contact'),
    path('contato/enviado/', views.ContactDoneView.as_view(), name='contact_done'),
    path(
        'painel/mensagens/',
        views.ContactMessageListView.as_view(),
        name='contact_message_list',
    ),
    path(
        'painel/mensagens/<int:pk>/',
        views.ContactMessageDetailView.as_view(),
        name='contact_message_detail',
    ),
    path(
        'painel/mensagens/<int:pk>/situacao/',
        views.ContactMessageStatusView.as_view(),
        name='contact_message_status',
    ),
]
