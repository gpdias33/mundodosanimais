"""Indicadores da tela inicial do painel, agregados pelo banco (seção 10 do PRD).

Na E0 só existe o app de acesso, então os indicadores de conteúdo entram nas etapas
seguintes. Cada indicador é um dicionário com rótulo, valor e a permissão que o libera.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group


def panel_indicators(user):
    """Indicadores visíveis para o usuário autenticado."""
    indicators = []

    if getattr(user, 'is_administrator', False):
        indicators.append({
            'label': 'Grupos de acesso',
            'value': Group.objects.count(),
            'hint': 'Perfis configurados no sistema',
        })
        indicators.append({
            'label': 'Usuários ativos',
            'value': get_user_model().objects.filter(is_active=True).count(),
            'hint': 'Contas internas liberadas para entrar',
        })

    return indicators
