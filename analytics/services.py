"""Contagem de visualizações, conforme as regras de privacidade (RN-023, RN-026).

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

from .models import ArticleViewDaily

logger = logging.getLogger(__name__)

REPEAT_WINDOW_SECONDS = 30 * 60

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


def _reader_code(request, article):
    """Código temporário do leitor, sem guardar IP (RN-026).

    A chave do dia entra no cálculo, então o mesmo leitor gera um código diferente
    amanhã e nada liga uma visita de hoje a uma de outro dia.
    """
    daily_key = timezone.localtime().strftime('%Y-%m-%d')
    raw = '|'.join(
        [
            daily_key,
            settings.SECRET_KEY,
            _client_ip(request),
            request.META.get('HTTP_USER_AGENT', ''),
            str(article.pk),
        ]
    )
    return f'view:{hashlib.sha256(raw.encode()).hexdigest()}'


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
