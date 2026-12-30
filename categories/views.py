"""Telas de categorias no painel (RF-019, RN-012)."""

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin

from .forms import CategoryForm
from .models import Category


class CategoryListView(SearchableListMixin, PanelViewMixin, ListView):
    """Lista em dois níveis, na ordem em que aparecem no menu."""

    permission_required = 'categories.view_category'
    model = Category
    template_name = 'category_list.html'
    context_object_name = 'categories'
    search_fields = ('name',)
    page_title = 'Categorias'

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('parent')
            .annotate(total=Count('articles'))
            .order_by('parent__order', 'parent__name', 'order', 'name')
        )


class CategoryDetailView(PanelViewMixin, DetailView):
    permission_required = 'categories.view_category'
    model = Category
    template_name = 'category_detail.html'
    context_object_name = 'category'
    page_title = 'Categoria'


class CategoryCreateView(PanelFormMixin, CreateView):
    permission_required = 'categories.add_category'
    model = Category
    form_class = CategoryForm
    template_name = 'category_create.html'
    success_url = reverse_lazy('category_list')
    success_message = 'Categoria "%(name)s" criada.'
    page_title = 'Nova categoria'


class CategoryUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'categories.change_category'
    model = Category
    form_class = CategoryForm
    template_name = 'category_update.html'
    success_url = reverse_lazy('category_list')
    success_message = 'Categoria "%(name)s" atualizada.'
    page_title = 'Editar categoria'


class CategoryDeleteView(PanelViewMixin, DeleteView):
    """Categoria em uso não é excluída: a tela diz o que precisa ser movido (RN-012)."""

    permission_required = 'categories.delete_category'
    model = Category
    template_name = 'category_delete.html'
    success_url = reverse_lazy('category_list')
    page_title = 'Excluir categoria'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.is_in_use:
            messages.error(request, self._in_use_message(self.object))
            return redirect('category_delete', pk=self.object.pk)
        messages.success(request, f'Categoria "{self.object.name}" excluída.')
        return super().post(request, *args, **kwargs)

    @staticmethod
    def _in_use_message(category):
        articles = category.articles.count()
        children = category.children.count()
        parts = []
        if articles:
            parts.append(f'{articles} artigo{"s" if articles > 1 else ""}')
        if children:
            parts.append(f'{children} subcategoria{"s" if children > 1 else ""}')
        return (
            f'A categoria "{category.name}" tem ' + ' e '.join(parts) + '. '
            'Mova o conteúdo ou desative a categoria em vez de excluí-la.'
        )
