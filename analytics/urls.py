"""Rotas das métricas, no painel."""

from django.urls import path

from . import views

urlpatterns = [
    path('painel/relatorios/cliques/', views.ClickReportView.as_view(), name='click_report'),
]
