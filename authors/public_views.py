"""Página pública do autor (RF-011)."""

from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from app import seo
from articles.public_views import ARTICLES_PER_PAGE, PublicArticleMixin

from .models import Author


class AuthorPublicDetailView(seo.SeoMixin, PublicArticleMixin, ListView):
    """Biografia e artigos do autor."""

    template_name = 'author_public_detail.html'
    context_object_name = 'articles'
    paginate_by = ARTICLES_PER_PAGE

    def get_queryset(self):
        self.author = get_object_or_404(
            Author.objects.select_related('photo').filter(is_active=True),
            slug=self.kwargs['slug'],
        )
        return self.public_articles().filter(author=self.author).order_by('-publish_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['author'] = self.author
        return context

    seo_type = 'profile'

    def get_seo_title(self):
        return self.author.name

    def get_seo_description(self):
        return self.author.bio or f'Artigos assinados por {self.author.name}.'

    def get_seo_image_url(self):
        return self.author.photo.file.url if self.author.photo else ''

    def get_seo_structured_data(self, context):
        person = {
            '@type': 'Person',
            'name': self.author.name,
            'url': seo.absolute(self.request, self.author.get_absolute_url()),
        }
        if self.author.credentials:
            person['jobTitle'] = self.author.credentials
        if self.author.bio:
            person['description'] = self.author.bio
        return [
            person,
            seo.breadcrumbs(
                self.request,
                [('Início', '/'), (self.author.name, self.author.get_absolute_url())],
            ),
        ]
