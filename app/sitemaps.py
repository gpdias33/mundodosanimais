"""Sitemap XML dinâmico (RF-036).

Só entra conteúdo público: artigo publicado, ou agendado com a data já alcançada
(RN-001). Arquivado fica de fora (RN-008). Como a consulta é feita a cada pedido, um
artigo novo aparece no sitemap assim que fica público (US-010).
"""

from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from articles.models import Article
from authors.models import Author
from categories.models import Category
from pages.models import Page
from tags.models import Tag


# O esquema (http/https) segue o da requisição: local é http, produção é https.


class StaticSitemap(Sitemap):
    """Páginas fixas do blog."""

    changefreq = 'daily'
    priority = 1.0

    def items(self):
        return ['home', 'contact']

    def location(self, item):
        return reverse(item)


class ArticleSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.9
    # Arquivos menores: com mil artigos, um único sitemap passaria de 150 KB.
    limit = 500

    def items(self):
        return Article.objects.public().order_by('-publish_at')

    def lastmod(self, article):
        return article.content_updated_at or article.publish_at


class CategorySitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        return Category.objects.active().order_by('order', 'name')

    def lastmod(self, category):
        return category.updated_at


class TagSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.4

    def items(self):
        # Tag sem artigo público não vira página útil.
        return Tag.objects.filter(articles__in=Article.objects.public()).distinct()

    def lastmod(self, tag):
        return tag.updated_at


class AuthorSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.4

    def items(self):
        return Author.objects.filter(
            is_active=True, articles__in=Article.objects.public()
        ).distinct()

    def lastmod(self, author):
        return author.updated_at


class PageSitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        return Page.objects.published().order_by('order', 'title')

    def lastmod(self, page):
        return page.updated_at


SITEMAPS = {
    'paginas-fixas': StaticSitemap,
    'artigos': ArticleSitemap,
    'categorias': CategorySitemap,
    'tags': TagSitemap,
    'autores': AuthorSitemap,
    'institucionais': PageSitemap,
}
