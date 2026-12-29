"""Dados do site disponíveis em todos os templates.

Lê da configuração por enquanto. Na E1, quando `SiteSetting` existir no app `pages`,
este processador passa a ler do banco.
"""

from django.conf import settings


def site(request):
    return {
        'site_name': settings.SITE_NAME,
        'site_url': settings.SITE_URL,
        'contact_email': settings.CONTACT_EMAIL,
    }
