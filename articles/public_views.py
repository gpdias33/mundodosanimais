"""Páginas públicas de artigo e busca (RF-004 a RF-007, RF-041).

Só é público o artigo publicado, ou agendado com a data já alcançada. Em qualquer
outro caso a URL responde 404 a quem não tem permissão (RN-001). Arquivado responde
410, ou 301 quando houver substituto (RN-008).
"""

from django.db.models import Case, IntegerField, Q, When
from django.http import Http404, HttpResponseGone, HttpResponsePermanentRedirect
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.generic import DetailView, ListView

from analytics.services import register_view
from app import seo
from app.text import normalize_search
from categories.models import Category
from products import rendering as product_rendering

from .models import Article, Status

ARTICLES_PER_PAGE = 12
RELATED_LIMIT = 4
PREVIEW_PERMISSION = 'articles.preview_article'


class PublicArticleMixin:
    """Consulta base das listagens públicas, com o que o card precisa."""

    def public_articles(self):
        return (
            Article.objects.public()
            .select_related('category', 'author', 'cover')
            .prefetch_related('tags')
        )


class ArticlePublicDetailView(seo.SeoMixin, DetailView):
    """Página do artigo (RF-004)."""

    template_name = 'article_public_detail.html'
    context_object_name = 'article'
    slug_field = 'slug'

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()

        if self.object.status == Status.ARCHIVED:
            return self._archived_response()

        if not self.object.is_public and not request.user.has_perm(PREVIEW_PERMISSION):
            raise Http404('Artigo não público.')

        register_view(request, self.object)
        context = self.get_context_data(object=self.object)
        return self.render_to_response(context)

    def get_object(self, queryset=None):
        return get_object_or_404(
            Article.objects.select_related('category', 'category__parent', 'author', 'cover',
                                           'replacement'),
            slug=self.kwargs['slug'],
        )

    def _archived_response(self):
        """Arquivado sai do ar: 301 para o substituto, ou 410 (RN-008)."""
        replacement = self.object.replacement
        if replacement and replacement.is_public:
            return HttpResponsePermanentRedirect(replacement.get_absolute_url())
        return HttpResponseGone(
            render_to_string('410.html', {'article': self.object}, request=self.request)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.object
        context['related_articles'] = self.related_articles(article)
        context['sources'] = article.sources.all()
        context['tags'] = article.tags.all()
        context['breadcrumbs'] = self.breadcrumbs(article)
        context['is_preview'] = not article.is_public

        # Produtos: cards no meio do texto e bloco ao final (RF-029, RF-030).
        from pages.models import SiteSetting

        disclosure = SiteSetting.load().commercial_disclosure
        context['body_html'] = product_rendering.render_body(article, disclosure)
        context['end_product_cards'] = product_rendering.end_block_cards(
            article,
            disclosure,
            first_is_new=not product_rendering.has_in_text_products(article),
        )
        return context

    # ---- SEO (RF-034, RF-035, RF-037)

    seo_type = 'article'

    def get_seo_title(self):
        return self.object.meta_title

    def get_seo_description(self):
        return self.object.meta_description

    def get_seo_robots(self):
        # Artigo ainda não público só é visto por quem tem permissão: fora do índice.
        return '' if self.object.is_public else 'noindex, nofollow'

    def get_seo_image_url(self):
        return self.object.cover.file.url if self.object.cover else ''

    def get_seo_structured_data(self, context):
        # A trilha é recalculada aqui: o `seo` é montado antes de a view acrescentar
        # as próprias chaves ao contexto.
        article = self.object
        organization_id = seo.absolute(self.request, '/') + '#organizacao'
        trail = [('Início', '/')]
        for item in self.breadcrumbs(article):
            trail.append((item.name, item.get_absolute_url()))
        trail.append((article.title, article.get_absolute_url()))
        return [
            seo.blog_posting(self.request, article, organization_id),
            seo.breadcrumbs(self.request, trail),
        ]

    @staticmethod
    def related_articles(article):
        """Até 4 relacionados: primeiro os escolhidos à mão, depois os parecidos."""
        chosen = list(
            article.related.public().select_related('category', 'cover')[:RELATED_LIMIT]
        )
        if len(chosen) >= RELATED_LIMIT:
            return chosen

        exclude = [item.pk for item in chosen] + [article.pk]
        similar = (
            Article.objects.public()
            .exclude(pk__in=exclude)
            .filter(Q(category=article.category) | Q(tags__in=article.tags.all()))
            .select_related('category', 'cover')
            .distinct()
            .order_by('-publish_at')[: RELATED_LIMIT - len(chosen)]
        )
        return chosen + list(similar)

    @staticmethod
    def breadcrumbs(article):
        """Trilha de navegação do artigo (RF-004)."""
        trail = []
        category = article.category
        if category:
            if category.parent:
                trail.append(category.parent)
            trail.append(category)
        return trail


class ArticleSearchView(seo.SeoMixin, PublicArticleMixin, ListView):
    """Busca por título, resumo, conteúdo, categoria e tags (RF-007)."""

    template_name = 'article_search.html'
    context_object_name = 'articles'
    paginate_by = ARTICLES_PER_PAGE

    def get_queryset(self):
        self.term = (self.request.GET.get('q') or '').strip()
        if not self.term:
            return Article.objects.none()

        normalized = normalize_search(self.term)
        return (
            self.public_articles()
            .filter(
                Q(search_title__icontains=normalized)
                | Q(search_text__icontains=normalized)
                | Q(category__name__icontains=self.term)
                | Q(tags__name__icontains=self.term)
            )
            .annotate(
                # Resultado no título vem antes de resultado só no corpo (US-003).
                title_match=Case(
                    When(search_title__icontains=normalized, then=0),
                    default=1,
                    output_field=IntegerField(),
                )
            )
            .distinct()
            .order_by('title_match', '-publish_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['term'] = self.term
        context['categories'] = Category.objects.active().roots().order_by('order', 'name')
        return context

    # A página de resultados não entra no índice (US-003).
    seo_robots = 'noindex, follow'

    def get_seo_title(self):
        return f'Busca: {self.term}' if self.term else 'Busca'

    def get_seo_description(self):
        return 'Resultados da busca no blog.'

    def get_seo_canonical_path(self):
        return reverse('article_search')
