"""Página pública do autor (RF-011)."""

from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from articles.public_views import ARTICLES_PER_PAGE, PublicArticleMixin

from .models import Author


class AuthorPublicDetailView(PublicArticleMixin, ListView):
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
