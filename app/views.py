"""Página inicial do blog e tela inicial do painel."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from . import metrics


class HomeView(TemplateView):
    """Início do blog. As listagens de artigos entram na E2."""

    template_name = 'home.html'


class PanelHomeView(LoginRequiredMixin, TemplateView):
    """Início do painel, com os indicadores de quem está autenticado (RF-039)."""

    template_name = 'panel_home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['indicators'] = metrics.panel_indicators(self.request.user)
        return context
