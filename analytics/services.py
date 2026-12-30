"""Contagem de visualizações e de cliques, com as regras de privacidade.

Uma visualização é uma abertura da página do artigo em um navegador. Repetições do
mesmo leitor em 30 minutos contam uma vez. Robôs conhecidos e usuários internos não
contam. O IP não é gravado: ele entra apenas no cálculo de um código temporário, com
chave trocada todo dia, guardado no cache e descartado ao vencer o intervalo.
"""

import hashlib
import logging
import re

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from .models import ArticleViewDaily, ProductClick

logger = logging.getLogger(__name__)

REPEAT_WINDOW_SECONDS = 30 * 60

# Cliques repetidos no mesmo item em 10 segundos contam uma vez (RN-024).
CLICK_WINDOW_SECONDS = 10

BOT_USER_AGENT = re.compile(
    r'bot|crawler|spider|crawling|slurp|bingpreview|facebookexternalhit|'
    r'whatsapp|telegram|preview|monitor|curl|wget|python-requests|headless',
    re.IGNORECASE,
)


def is_bot(user_agent):
    """Diz se o agente se identifica como robô."""
    return bool(BOT_USER_AGENT.search(user_agent or ''))


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def _code(request, *parts):
    """Código temporário do leitor, sem guardar IP (RN-026).

    A chave do dia entra no cálculo, então o mesmo leitor gera um código diferente
    amanhã e nada liga um evento de hoje a um de outro dia.
    """
    daily_key = timezone.localtime().strftime('%Y-%m-%d')
    raw = '|'.join(
        [
            daily_key,
            settings.SECRET_KEY,
            _client_ip(request),
            request.META.get('HTTP_USER_AGENT', ''),
            *[str(part) for part in parts],
        ]
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def _reader_code(request, article):
    """Código temporário do leitor, sem guardar IP (RN-026).

    A chave do dia entra no cálculo, então o mesmo leitor gera um código diferente
    amanhã e nada liga uma visita de hoje a uma de outro dia.
    """
    return f'view:{_code(request, article.pk)}'


def register_view(request, article):
    """Soma uma visualização, se ela contar. Devolve True quando somou.

    Falhas são registradas em log e não derrubam a página: a leitura do artigo não
    depende da métrica.
    """
    if request.user.is_authenticated:
        return False
    if is_bot(request.META.get('HTTP_USER_AGENT', '')):
        return False

    code = _reader_code(request, article)
    if cache.get(code):
        return False

    try:
        ArticleViewDaily.add_view(article)
    except Exception:  # pragma: no cover - a métrica nunca quebra a leitura
        logger.exception('Falha ao registrar visualização do artigo %s', article.pk)
        return False

    cache.set(code, True, REPEAT_WINDOW_SECONDS)
    return True


def register_click(request, product, article=None):
    """Registra um clique em link de produto (RF-031, RN-024).

    Devolve True quando gravou. Nunca levanta exceção: o leitor precisa chegar ao
    marketplace mesmo se o registro falhar (US-009).
    """
    if request.user.is_authenticated:
        return False
    if is_bot(request.META.get('HTTP_USER_AGENT', '')):
        return False

    code = f'click:{_code(request, product.pk, article.pk if article else 0)}'
    if cache.get(code):
        return False

    try:
        ProductClick.objects.create(product=product, article=article)
    except Exception:  # pragma: no cover - a métrica nunca segura o leitor
        logger.exception('Falha ao registrar clique no produto %s', product.pk)
        return False

    cache.set(code, True, CLICK_WINDOW_SECONDS)
    return True
