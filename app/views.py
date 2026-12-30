"""Página inicial do blog e tela inicial do painel."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Prefetch, Sum
from django.views.generic import ListView, TemplateView

from articles.public_views import PublicArticleMixin
from categories.models import Category

from . import metrics

RECENT_LIMIT = 9
FEATURED_LIMIT = 4
POPULAR_LIMIT = 5


class HomeView(PublicArticleMixin, ListView):
    """Início do blog: destaques, recentes, populares e categorias (RF-001).

    Um bloco sem conteúdo não aparece: o template só mostra a seção que tem artigo
    (US-001).
    """

    template_name = 'home.html'
    context_object_name = 'recent_articles'

    def get_queryset(self):
        return self.public_articles().order_by('-publish_at')[:RECENT_LIMIT]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['featured_articles'] = (
            self.public_articles()
            .filter(is_featured=True)
            .order_by('featured_order', '-publish_at')[:FEATURED_LIMIT]
        )
        context['popular_articles'] = (
            self.public_articles()
            .annotate(views=Sum('daily_views__count'))
            .filter(views__gt=0)
            .order_by('-views')[:POPULAR_LIMIT]
        )
        context['categories'] = (
            Category.objects.active()
            .roots()
            .prefetch_related(Prefetch('children', queryset=Category.objects.active()))
            .order_by('order', 'name')
        )
        return context


class PanelHomeView(LoginRequiredMixin, TemplateView):
    """Início do painel, com os indicadores de quem está autenticado (RF-039)."""

    template_name = 'panel_home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['indicators'] = metrics.panel_indicators(self.request.user)
        return context
