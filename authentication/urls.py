"""Rotas de acesso, todas sob /painel/ (seção 10 do PRD)."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/entrar/', views.LoginView.as_view(), name='login'),
    path('painel/sair/', views.LogoutView.as_view(), name='logout'),
    path(
        'painel/alterar-senha/',
        views.PasswordChangeView.as_view(),
        name='password_change',
    ),
    path(
        'painel/alterar-senha/pronto/',
        views.PasswordChangeDoneView.as_view(),
        name='password_change_done',
    ),
    path('painel/senha/', views.PasswordResetView.as_view(), name='password_reset'),
    path(
        'painel/senha/enviado/',
        views.PasswordResetDoneView.as_view(),
        name='password_reset_done',
    ),
    path(
        'painel/senha/nova/<uidb64>/<token>/',
        views.PasswordResetConfirmView.as_view(),
        name='password_reset_confirm',
    ),
    path(
        'painel/senha/pronto/',
        views.PasswordResetCompleteView.as_view(),
        name='password_reset_complete',
    ),
]
