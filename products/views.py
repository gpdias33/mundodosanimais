"""Telas de produtos no painel (RF-027, RF-028).

Cadastrar produtos e marketplaces é do Administrador (seção 3 do PRD). Editores e
redatores só consultam, para inserir a referência no artigo.
"""

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin

from .forms import ProductForm
from .models import Product


class ProductListView(SearchableListMixin, PanelViewMixin, ListView):
    permission_required = 'products.view_product'
    model = Product
    template_name = 'product_list.html'
    context_object_name = 'products'
    paginate_by = 20
    search_fields = ('name', 'description', 'notes')
    page_title = 'Produtos'

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related('marketplace', 'category', 'image')
            .annotate(total_clicks=Count('clicks'))
        )
        situation = self.request.GET.get('situacao')
        if situation == 'ativos':
            queryset = queryset.filter(is_active=True)
        elif situation == 'inativos':
            queryset = queryset.filter(is_active=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_situation'] = self.request.GET.get('situacao', '')
        return context


class ProductDetailView(PanelViewMixin, DetailView):
    permission_required = 'products.view_product'
    model = Product
    template_name = 'product_detail.html'
    context_object_name = 'product'
    page_title = 'Produto'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['articles'] = (
            self.object.article_products.select_related('article').order_by('article__title')
        )
        return context


class ProductCreateView(PanelFormMixin, CreateView):
    permission_required = 'products.add_product'
    model = Product
    form_class = ProductForm
    template_name = 'product_create.html'
    success_message = 'Produto "%(name)s" criado.'
    page_title = 'Novo produto'

    def get_success_url(self):
        return reverse_lazy('product_detail', args=[self.object.pk])


class ProductUpdateView(PanelFormMixin, UpdateView):
    """Trocar o link aqui atualiza todos os artigos, porque eles só guardam a
    referência ao cadastro (RN-015)."""

    permission_required = 'products.change_product'
    model = Product
    form_class = ProductForm
    template_name = 'product_update.html'
    success_message = 'Produto "%(name)s" atualizado.'
    page_title = 'Editar produto'

    def get_success_url(self):
        return reverse_lazy('product_detail', args=[self.object.pk])


class ProductDeleteView(PanelViewMixin, DeleteView):
    """Produto usado em artigo não é excluído: desative (RN-016)."""

    permission_required = 'products.delete_product'
    model = Product
    template_name = 'product_delete.html'
    context_object_name = 'product'
    success_url = reverse_lazy('product_list')
    page_title = 'Excluir produto'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        total = self.object.article_products.count()
        if total:
            messages.error(
                request,
                f'Este produto aparece em {total} artigo{"s" if total > 1 else ""}. '
                'Desative o produto em vez de excluí-lo: o card some sem quebrar o texto.',
            )
            return redirect('product_delete', pk=self.object.pk)
        messages.success(request, f'Produto "{self.object.name}" excluído.')
        return super().post(request, *args, **kwargs)
