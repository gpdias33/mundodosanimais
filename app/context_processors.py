"""Dados do site disponíveis em todos os templates.

Vêm das configurações gerais gravadas no painel (RF-042), com o menu de categorias
e as páginas institucionais que o cabeçalho e o rodapé usam.
"""

from django.conf import settings


def site(request):
    """Nome, contato, avisos, menu e rodapé.

    As consultas são leves e ficam em cache: `SiteSetting.load()` guarda o registro,
    e categorias e páginas são poucas dezenas de linhas.
    """
    from categories.models import Category
    from pages.models import Page, SiteSetting

    setting = SiteSetting.load()
    footer_pages = list(
        Page.objects.published().filter(show_in_footer=True).order_by('order', 'title')
    )

    return {
        'site_setting': setting,
        'site_name': setting.site_name or settings.SITE_NAME,
        'site_tagline': setting.tagline,
        'site_url': settings.SITE_URL,
        'contact_email': setting.contact_email or settings.CONTACT_EMAIL,
        'commercial_disclosure': setting.commercial_disclosure,
        'social_links': setting.social_links,
        'menu_categories': (
            Category.objects.active().roots().order_by('order', 'name')
        ),
        'footer_pages': footer_pages,
        # O link de contato tem rota própria: só entra à parte se a página não estiver
        # publicada no rodapé.
        'footer_has_contact': any(page.slug == 'contato' for page in footer_pages),
    }


def security(request):
    """Expõe o `nonce` da CSP para os blocos `<script>` da própria página."""
    return {'csp_nonce': getattr(request, 'csp_nonce', '')}
