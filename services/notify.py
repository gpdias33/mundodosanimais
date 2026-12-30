"""Avisos por e-mail. Única porta de saída para serviços externos (seção 10 do PRD).

No ambiente local o e-mail aparece no terminal. Em qualquer ambiente, uma falha de
envio é registrada em log e não desfaz o que já foi gravado (US-004).
"""

import logging

from django.conf import settings
from django.core.mail import send_mail
from django.urls import reverse

logger = logging.getLogger(__name__)


def _recipient():
    from pages.models import SiteSetting

    setting = SiteSetting.load()
    return setting.contact_email or settings.CONTACT_EMAIL


def notify_contact_message(message):
    """Avisa o responsável sobre uma mensagem de contato nova (RF-009).

    Devolve True se o e-mail saiu. A mensagem já está salva no painel de qualquer
    forma: o aviso é um extra, não a entrega.
    """
    recipient = _recipient()
    if not recipient:
        logger.warning('Mensagem de contato %s sem destinatário de aviso.', message.pk)
        return False

    panel_url = f'{settings.SITE_URL}{reverse("contact_message_detail", args=[message.pk])}'
    body = (
        f'Nova mensagem de contato no {settings.SITE_NAME}.\n\n'
        f'De: {message.name} <{message.email}>\n'
        f'Assunto: {message.subject or "(sem assunto)"}\n\n'
        f'{message.message}\n\n'
        f'Responder pelo painel: {panel_url}\n'
    )

    try:
        send_mail(
            subject=f'[{settings.SITE_NAME}] Nova mensagem de contato',
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=False,
        )
    except Exception:
        logger.exception('Falha ao avisar sobre a mensagem de contato %s', message.pk)
        return False
    return True
