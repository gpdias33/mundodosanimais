"""Relatório de cliques em links de produtos (RF-032).

Clique não é venda nem comissão: a tela diz isso em letras claras, e vendas são
conferidas na conta de cada marketplace (RN-020).
"""

import csv
from datetime import timedelta

from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone
from django.views.generic import ListView

from app.mixins import PanelViewMixin
from articles.models import Article
from products.models import Product

from .models import ProductClick

DEFAULT_DAYS = 30


class ClickReportView(PanelViewMixin, ListView):
    """Cliques por produto, artigo e período, com exportação CSV (RF-032)."""

    permission_required = 'analytics.view_productclick'
    template_name = 'click_report.html'
    context_object_name = 'rows'
    page_title = 'Relatório de cliques'

    def get_filters(self):
        """Lê o período e os filtros da URL, com os últimos 30 dias por padrão."""
        today = timezone.localdate()
        start = self.request.GET.get('de') or (today - timedelta(days=DEFAULT_DAYS)).isoformat()
        end = self.request.GET.get('ate') or today.isoformat()
        return {
            'start': start,
            'end': end,
            'product': self.request.GET.get('produto', ''),
            'article': self.request.GET.get('artigo', ''),
        }

    def get_queryset(self):
        self.filters = self.get_filters()
        queryset = ProductClick.objects.select_related('product', 'article')

        try:
            start = timezone.datetime.fromisoformat(self.filters['start'])
            end = timezone.datetime.fromisoformat(self.filters['end'])
        except ValueError:
            return ProductClick.objects.none()

        day_start = timezone.datetime.min.time()
        day_end = timezone.datetime.max.time()
        queryset = queryset.filter(
            clicked_at__gte=timezone.make_aware(
                timezone.datetime.combine(start.date(), day_start)
            ),
            clicked_at__lte=timezone.make_aware(
                timezone.datetime.combine(end.date(), day_end)
            ),
        )

        if self.filters['product'].isdigit():
            queryset = queryset.filter(product_id=int(self.filters['product']))
        if self.filters['article'].isdigit():
            queryset = queryset.filter(article_id=int(self.filters['article']))

        return (
            queryset.values(
                'product__id', 'product__name', 'article__id', 'article__title'
            )
            .annotate(total=Count('id'))
            .order_by('-total', 'product__name')
        )

    def get(self, request, *args, **kwargs):
        if request.GET.get('formato') == 'csv':
            self.object_list = self.get_queryset()
            return self.csv_response()
        return super().get(request, *args, **kwargs)

    def csv_response(self):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        filename = f'cliques-{self.filters["start"]}-a-{self.filters["end"]}.csv'
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.write('﻿')  # BOM: o Excel abre os acentos corretamente.

        writer = csv.writer(response, delimiter=';')
        writer.writerow(['Produto', 'Artigo', 'Cliques', 'Período'])
        period = f'{self.filters["start"]} a {self.filters["end"]}'
        for row in self.object_list:
            writer.writerow(
                [
                    row['product__name'],
                    row['article__title'] or 'sem artigo de origem',
                    row['total'],
                    period,
                ]
            )
        writer.writerow([])
        writer.writerow(['Clique não é venda nem comissão (RN-020).'])
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filters'] = self.filters
        context['total_clicks'] = sum(row['total'] for row in context['rows'])
        context['products'] = Product.objects.order_by('name')
        context['articles'] = Article.objects.order_by('title')
        context['query_string'] = self.request.GET.urlencode()
        return context
