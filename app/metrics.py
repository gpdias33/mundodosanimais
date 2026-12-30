"""Indicadores da tela inicial do painel (RF-040).

Os números vêm do banco, com a agregação feita por ele. Cada bloco só aparece para
quem tem a permissão correspondente — o menu esconde, e a consulta também (US-011).
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db.models import Count, Sum
from django.utils import timezone

POPULAR_LIMIT = 5
SCHEDULED_LIMIT = 5
CLICK_DAYS = 30


def panel_indicators(user):
    """Números grandes do topo da tela, conforme o perfil."""
    from articles.models import Article, Status

    indicators = []
    own = not user.has_perm('articles.publish_article')
    articles = Article.objects.filter(created_by=user) if own else Article.objects.all()

    if user.has_perm('articles.view_article'):
        counts = {
            row['status']: row['total']
            for row in articles.values('status').annotate(total=Count('id'))
        }
        labels = {
            Status.DRAFT: ('Rascunhos', 'Artigos em escrita'),
            Status.IN_REVIEW: ('Em revisão', 'Esperando o editor'),
            Status.SCHEDULED: ('Agendados', 'Com data marcada'),
            Status.PUBLISHED: ('Publicados', 'No ar agora'),
        }
        for status, (label, hint) in labels.items():
            indicators.append(
                {'label': label, 'value': counts.get(status, 0), 'hint': hint}
            )

    if user.has_perm('analytics.view_productclick'):
        from analytics.models import ProductClick

        since = timezone.now() - timedelta(days=CLICK_DAYS)
        indicators.append(
            {
                'label': 'Cliques em produtos',
                'value': ProductClick.objects.filter(clicked_at__gte=since).count(),
                'hint': f'Últimos {CLICK_DAYS} dias. Clique não é venda (RN-020)',
            }
        )

    if getattr(user, 'is_administrator', False):
        indicators.append(
            {
                'label': 'Usuários ativos',
                'value': get_user_model().objects.filter(is_active=True).count(),
                'hint': 'Contas internas liberadas para entrar',
            }
        )
        indicators.append(
            {
                'label': 'Grupos de acesso',
                'value': Group.objects.count(),
                'hint': 'Perfis configurados no sistema',
            }
        )

    return indicators


def panel_lists(user):
    """Listas de apoio: próximos agendamentos, mais lidos e produtos com cliques."""
    from analytics.models import ProductClick
    from articles.models import Article, Status

    data = {'scheduled': [], 'popular': [], 'clicked': []}

    if not user.has_perm('articles.view_article'):
        return data

    own = not user.has_perm('articles.publish_article')
    articles = Article.objects.filter(created_by=user) if own else Article.objects.all()

    data['scheduled'] = list(
        articles.filter(status=Status.SCHEDULED, publish_at__gte=timezone.now())
        .select_related('author')
        .order_by('publish_at')[:SCHEDULED_LIMIT]
    )

    data['popular'] = list(
        articles.public()
        .annotate(views=Sum('daily_views__count'))
        .filter(views__gt=0)
        .order_by('-views')[:POPULAR_LIMIT]
    )

    if user.has_perm('analytics.view_productclick'):
        since = timezone.now() - timedelta(days=CLICK_DAYS)
        data['clicked'] = list(
            ProductClick.objects.filter(clicked_at__gte=since)
            .values('product__id', 'product__name')
            .annotate(total=Count('id'))
            .order_by('-total')[:POPULAR_LIMIT]
        )

    return data
