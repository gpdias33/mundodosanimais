"""Página pública de categoria e subcategoria (RF-002, RN-011)."""

from django.shortcuts import get_object_or_404
from django.views.generic import ListView

from app import seo
from articles.public_views import ARTICLES_PER_PAGE, PublicArticleMixin

from .models import Category


class CategoryPublicDetailView(seo.SeoMixin, PublicArticleMixin, ListView):
    """Artigos da categoria e das subcategorias, do mais novo ao mais antigo."""

    template_name = 'category_public_detail.html'
    context_object_name = 'articles'
    paginate_by = ARTICLES_PER_PAGE

    def get_queryset(self):
        self.category = self.get_category()
        return (
            self.public_articles()
            .filter(category__in=self.category.self_and_descendants())
            .order_by('-publish_at')
        )

    def get_category(self):
        """Resolve `/categorias/caes/` e `/categorias/caes/racas/`."""
        parent_slug = self.kwargs.get('parent_slug')
        slug = self.kwargs['slug']

        if parent_slug:
            parent = get_object_or_404(
                Category.objects.active().roots(), slug=parent_slug
            )
            return get_object_or_404(
                Category.objects.active().filter(parent=parent), slug=slug
            )
        return get_object_or_404(Category.objects.active().roots(), slug=slug)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['breadcrumbs'] = [self.category.parent] if self.category.parent_id else []
        context['children'] = self.category.children.active().order_by('order', 'name')
        context['other_categories'] = (
            Category.objects.active()
            .roots()
            .exclude(pk=(self.category.parent_id or self.category.pk))
            .order_by('order', 'name')[:6]
        )
        return context

    # ---- SEO

    def get_seo_title(self):
        return self.category.meta_title

    def get_seo_description(self):
        return self.category.meta_description or (
            f'Artigos sobre {self.category.name} no blog.'
        )

    def get_seo_structured_data(self, context):
        trail = [('Início', '/')]
        if self.category.parent_id:
            trail.append((self.category.parent.name, self.category.parent.get_absolute_url()))
        trail.append((self.category.name, self.category.get_absolute_url()))
        return [seo.breadcrumbs(self.request, trail)]
