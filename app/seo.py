"""Metadados, URL canônica e dados estruturados (RF-034, RF-035, RF-037).

Cada página pública entrega um dicionário `seo` para o `base.html`. Quando o título
ou a descrição de SEO não são preenchidos à mão, o valor é gerado do conteúdo
(US-010), sempre dentro dos limites que os buscadores exibem.
"""

import json

from django.utils.html import strip_tags

TITLE_LIMIT = 70
DESCRIPTION_LIMIT = 160


def shorten(value, limit):
    """Corta o texto no limite, sem cortar palavra ao meio."""
    text = ' '.join(strip_tags(value or '').split())
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rstrip()
    if ' ' in cut:
        cut = cut[: cut.rfind(' ')]
    return f'{cut}…'


def absolute(request, path):
    """Endereço absoluto, a partir do host da requisição."""
    return request.build_absolute_uri(path)


def jsonld(data):
    """Serializa um bloco de dados estruturados para dentro de um `<script>`.

    O `</` é escapado para que nenhum conteúdo feche a tag antes da hora.
    """
    return json.dumps(data, ensure_ascii=False).replace('</', r'<\/')


def organization(request, setting, logo_url=None):
    """Dados da publicação, usados em todas as páginas (RF-037)."""
    data = {
        '@type': 'Organization',
        '@id': absolute(request, '/') + '#organizacao',
        'name': setting.site_name,
        'url': absolute(request, '/'),
    }
    if setting.tagline:
        data['description'] = setting.tagline
    if logo_url:
        data['logo'] = absolute(request, logo_url)
    links = [url for _, url in setting.social_links]
    if links:
        data['sameAs'] = links
    if setting.contact_email:
        data['email'] = setting.contact_email
    return data


def breadcrumbs(request, trail):
    """`BreadcrumbList` a partir de pares (nome, endereço) (RF-037)."""
    return {
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {
                '@type': 'ListItem',
                'position': position,
                'name': name,
                'item': absolute(request, path),
            }
            for position, (name, path) in enumerate(trail, start=1)
        ],
    }


def blog_posting(request, article, organization_id):
    """`BlogPosting` do artigo (RF-037)."""
    data = {
        '@type': 'BlogPosting',
        'mainEntityOfPage': {
            '@type': 'WebPage',
            '@id': absolute(request, article.get_absolute_url()),
        },
        'headline': shorten(article.title, 110),
        'description': article.meta_description,
        'inLanguage': 'pt-BR',
        'publisher': {'@id': organization_id},
    }
    if article.publish_at:
        data['datePublished'] = article.publish_at.isoformat()
        data['dateModified'] = (article.content_updated_at or article.publish_at).isoformat()
    if article.author:
        author = {'@type': 'Person', 'name': article.author.name}
        if article.author.slug:
            author['url'] = absolute(request, article.author.get_absolute_url())
        if article.author.credentials:
            author['jobTitle'] = article.author.credentials
        data['author'] = author
    if article.cover:
        data['image'] = [absolute(request, article.cover.file.url)]
    if article.category:
        data['articleSection'] = article.category.name
    tags = [tag.name for tag in article.tags.all()]
    if tags:
        data['keywords'] = tags
    return data


class SeoMixin:
    """Monta o bloco `seo` de uma página pública.

    As views sobrescrevem `seo_title`, `seo_description`, `seo_robots`,
    `seo_image_url` e `seo_structured_data`.
    """

    seo_title = ''
    seo_description = ''
    seo_robots = ''
    seo_type = 'website'

    def get_seo_title(self):
        return self.seo_title

    def get_seo_description(self):
        return self.seo_description

    def get_seo_robots(self):
        return self.seo_robots

    def get_seo_image_url(self):
        return ''

    def get_seo_canonical_path(self):
        """Cada página de uma listagem é canônica para si mesma (seção 9 do PRD)."""
        path = self.request.path
        page = self.request.GET.get('page')
        if page and page != '1':
            return f'{path}?page={page}'
        return path

    def get_seo_structured_data(self, context):
        """Blocos de dados estruturados da página, além do `Organization`."""
        return []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        setting = context.get('site_setting')
        if setting is None:
            from pages.models import SiteSetting

            setting = SiteSetting.load()

        logo_url = setting.logo.file.url if setting.logo else None
        org = organization(self.request, setting, logo_url)

        graph = [org] + list(self.get_seo_structured_data(context))
        canonical = absolute(self.request, self.get_seo_canonical_path())
        image = self.get_seo_image_url()

        context['seo'] = {
            'title': shorten(self.get_seo_title() or setting.site_name, TITLE_LIMIT),
            'description': shorten(
                self.get_seo_description() or setting.tagline, DESCRIPTION_LIMIT
            ),
            'canonical': canonical,
            'robots': self.get_seo_robots(),
            'type': self.seo_type,
            'image': absolute(self.request, image) if image else '',
            'site_name': setting.site_name,
            'jsonld': jsonld({'@context': 'https://schema.org', '@graph': graph}),
        }
        return context
