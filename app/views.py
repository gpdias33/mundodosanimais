"""Página inicial do blog, tela inicial do painel e robots.txt."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Prefetch, Sum
from django.urls import reverse
from django.views.generic import ListView, TemplateView

from articles.public_views import PublicArticleMixin
from categories.models import Category
from pages.models import SiteSetting

from . import metrics
from .seo import SeoMixin, absolute

RECENT_LIMIT = 9
FEATURED_LIMIT = 4
POPULAR_LIMIT = 5


class HomeView(SeoMixin, PublicArticleMixin, ListView):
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

    def get_seo_title(self):
        """Sem título próprio, vale o nome do site com a frase de apoio."""
        setting = SiteSetting.load()
        if setting.tagline:
            return f'{setting.site_name} · {setting.tagline}'
        return setting.site_name


class RobotsView(TemplateView):
    """`robots.txt` com o endereço do sitemap (RF-036)."""

    template_name = 'robots.txt'
    content_type = 'text/plain'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sitemap_url'] = absolute(self.request, reverse('sitemap_index'))
        return context


class PanelHomeView(LoginRequiredMixin, TemplateView):
    """Início do painel, com os indicadores de quem está autenticado (RF-039)."""

    template_name = 'panel_home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['indicators'] = metrics.panel_indicators(self.request.user)
        context.update(metrics.panel_lists(self.request.user))
        return context
