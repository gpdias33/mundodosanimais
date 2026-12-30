"""Saneamento do HTML do editor, por lista de permissões (RF-014, RNF-008).

O que o editor grava é exibido como HTML, então nada que chegue do formulário é
aceito sem passar por aqui. Código perigoso, como `<script>`, é removido ao salvar
(US-005). O vídeo incorporado só é aceito das fontes permitidas (RF-014).
"""

import html as html_module
import re
from urllib.parse import urlparse

import nh3

# Marcação permitida no corpo do artigo: subtítulos, listas, citações, tabelas,
# links, imagens com legenda e vídeo incorporado.
ALLOWED_TAGS = {
    'p', 'br', 'hr', 'strong', 'em', 'u', 's', 'sub', 'sup', 'blockquote', 'cite',
    'h2', 'h3', 'h4',
    'ul', 'ol', 'li',
    'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td', 'caption',
    'a', 'img', 'figure', 'figcaption',
    'iframe',
    'code', 'pre', 'span', 'div',
}

ALLOWED_ATTRIBUTES = {
    # O `rel` não entra aqui: quem o define é o `link_rel` do saneador. Os links de
    # produto (RN-017) são montados pelo template, não gravados no corpo.
    'a': {'href', 'title', 'target'},
    'img': {'src', 'alt', 'title', 'width', 'height', 'loading'},
    'iframe': {
        'src', 'title', 'width', 'height', 'allow', 'allowfullscreen',
        'frameborder', 'loading',
    },
    'th': {'colspan', 'rowspan', 'scope'},
    'td': {'colspan', 'rowspan'},
    'table': {'class'},
    'div': {'class'},
    'span': {'class'},
}

ALLOWED_URL_SCHEMES = {'http', 'https', 'mailto'}

# Fontes permitidas para vídeo incorporado (RF-014).
ALLOWED_EMBED_HOSTS = {
    'www.youtube.com',
    'youtube.com',
    'www.youtube-nocookie.com',
    'youtube-nocookie.com',
    'player.vimeo.com',
}

IFRAME = re.compile(r'<iframe\b[^>]*>.*?</iframe>|<iframe\b[^>]*/?>', re.IGNORECASE | re.DOTALL)
IFRAME_SRC = re.compile(r'src\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)


def _embed_is_allowed(tag):
    """Diz se o `iframe` aponta para uma fonte de vídeo permitida."""
    match = IFRAME_SRC.search(tag)
    if not match:
        return False
    url = urlparse(match.group(1).strip())
    if url.scheme and url.scheme.lower() != 'https':
        return False
    return url.hostname in ALLOWED_EMBED_HOSTS


def _drop_foreign_embeds(value):
    """Remove os `iframe` de fontes não permitidas antes do saneamento."""
    def keep(match):
        return match.group(0) if _embed_is_allowed(match.group(0)) else ''

    return IFRAME.sub(keep, value)


def sanitize_body(value):
    """Devolve o HTML do artigo apenas com a marcação permitida."""
    if not value:
        return ''
    return nh3.clean(
        _drop_foreign_embeds(value),
        tags=ALLOWED_TAGS,
        attributes={tag: set(attrs) for tag, attrs in ALLOWED_ATTRIBUTES.items()},
        url_schemes=ALLOWED_URL_SCHEMES,
        link_rel='noopener noreferrer',
        strip_comments=True,
    )


def sanitize_text(value):
    """Devolve texto puro, sem marcação. Usado em resumos e descrições.

    O resultado é texto, não HTML: as entidades voltam ao caractere original, e quem
    exibe escapa de novo, como o Django já faz por padrão.
    """
    if not value:
        return ''
    cleaned = nh3.clean(value, tags=set(), attributes={}, strip_comments=True)
    return html_module.unescape(cleaned).strip()
