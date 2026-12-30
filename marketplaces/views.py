"""Telas de marketplaces no painel (RF-026)."""

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin

from .forms import MarketplaceForm
from .models import Marketplace


class MarketplaceListView(PanelViewMixin, ListView):
    permission_required = 'marketplaces.view_marketplace'
    model = Marketplace
    template_name = 'marketplace_list.html'
    context_object_name = 'marketplaces'
    page_title = 'Marketplaces'

    def get_queryset(self):
        return super().get_queryset().annotate(total_products=Count('products'))


class MarketplaceCreateView(PanelFormMixin, CreateView):
    permission_required = 'marketplaces.add_marketplace'
    model = Marketplace
    form_class = MarketplaceForm
    template_name = 'marketplace_create.html'
    success_url = reverse_lazy('marketplace_list')
    success_message = 'Marketplace "%(name)s" criado.'
    page_title = 'Novo marketplace'


class MarketplaceUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'marketplaces.change_marketplace'
    model = Marketplace
    form_class = MarketplaceForm
    template_name = 'marketplace_update.html'
    success_url = reverse_lazy('marketplace_list')
    success_message = 'Marketplace "%(name)s" atualizado.'
    page_title = 'Editar marketplace'


class MarketplaceDeleteView(PanelViewMixin, DeleteView):
    """Marketplace com produtos é protegido (seção 11 do PRD)."""

    permission_required = 'marketplaces.delete_marketplace'
    model = Marketplace
    template_name = 'marketplace_delete.html'
    context_object_name = 'marketplace'
    success_url = reverse_lazy('marketplace_list')
    page_title = 'Excluir marketplace'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.is_in_use:
            total = self.object.products.count()
            messages.error(
                request,
                f'Este marketplace tem {total} produto{"s" if total > 1 else ""}. '
                'Desative-o em vez de excluí-lo.',
            )
            return redirect('marketplace_delete', pk=self.object.pk)
        messages.success(request, f'Marketplace "{self.object.name}" excluído.')
        return super().post(request, *args, **kwargs)
