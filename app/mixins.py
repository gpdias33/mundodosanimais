"""Peças comuns às telas do painel.

Toda view do painel verifica login e permissão no servidor, não só no menu
(seção 10 do PRD, US-011).
"""

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin


class PanelViewMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Base das telas do painel: exige login e a permissão declarada na view."""

    raise_exception = False
    page_title = ''

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault('page_title', self.page_title)
        return context


class PanelFormMixin(SuccessMessageMixin, PanelViewMixin):
    """Telas de cadastro e edição, com aviso de sucesso (seção 9: estados previstos)."""


class SearchableListMixin:
    """Busca simples por `?q=` nas listagens do painel."""

    search_fields = ()

    def get_queryset(self):
        queryset = super().get_queryset()
        term = (self.request.GET.get('q') or '').strip()
        if term and self.search_fields:
            from django.db.models import Q

            condition = Q()
            for field in self.search_fields:
                condition |= Q(**{f'{field}__icontains': term})
            queryset = queryset.filter(condition)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_term'] = (self.request.GET.get('q') or '').strip()
        return context
