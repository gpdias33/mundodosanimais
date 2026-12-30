"""Página pública de tag (RF-003)."""

from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from articles.public_views import ARTICLES_PER_PAGE, PublicArticleMixin

from .models import Tag


class TagPublicDetailView(PublicArticleMixin, ListView):
    """Artigos com a tag, paginados."""

    template_name = 'tag_public_detail.html'
    context_object_name = 'articles'
    paginate_by = ARTICLES_PER_PAGE

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs['slug'])
        return self.public_articles().filter(tags=self.tag).order_by('-publish_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tag'] = self.tag
        return context
