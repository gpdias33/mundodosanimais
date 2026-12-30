"""Cabeçalhos de segurança da resposta (RNF-008).

O Django já cuida de HSTS, nosniff, referrer e clickjacking pelas configurações.
Aqui entram os que ele não tem: a política de conteúdo (CSP) e a de permissões.

A CSP é restritiva por padrão: tudo vem do próprio site, com exceções declaradas
para as fontes do Google, as imagens enviadas e o vídeo incorporado das fontes
permitidas (RF-014). Blocos `<script>` próprios da página, como os dados
estruturados, usam o `nonce` gerado a cada requisição.
"""

import secrets

CSP_HEADER = 'Content-Security-Policy'
CSP_REPORT_HEADER = 'Content-Security-Policy-Report-Only'

PERMISSIONS_POLICY = (
    'accelerometer=(), ambient-light-sensor=(), autoplay=(), camera=(), '
    'display-capture=(), encrypted-media=(), geolocation=(), gyroscope=(), '
    'magnetometer=(), microphone=(), midi=(), payment=(), usb=()'
)

# Fontes permitidas para vídeo incorporado, iguais às do saneamento (app/html.py).
EMBED_SOURCES = (
    'https://www.youtube.com',
    'https://www.youtube-nocookie.com',
    'https://player.vimeo.com',
)

FONT_STYLE_SOURCES = ('https://fonts.googleapis.com',)
FONT_FILE_SOURCES = ('https://fonts.gstatic.com',)


def build_policy(nonce, debug=False):
    """Monta a política de conteúdo da resposta."""
    directives = [
        "default-src 'self'",
        f"script-src 'self' 'nonce-{nonce}'",
        "style-src 'self' " + ' '.join(FONT_STYLE_SOURCES),
        "font-src 'self' " + ' '.join(FONT_FILE_SOURCES),
        "img-src 'self' data:",
        "connect-src 'self'",
        'frame-src ' + ' '.join(EMBED_SOURCES),
        "form-action 'self'",
        "base-uri 'self'",
        "frame-ancestors 'none'",
        "object-src 'none'",
    ]
    if not debug:
        directives.append('upgrade-insecure-requests')
    return '; '.join(directives)


class SecurityHeadersMiddleware:
    """Acrescenta CSP e Permissions-Policy a cada resposta."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # O `nonce` precisa existir antes da renderização do template.
        request.csp_nonce = secrets.token_urlsafe(16)

        response = self.get_response(request)

        if CSP_HEADER in response.headers or CSP_REPORT_HEADER in response.headers:
            return response

        from django.conf import settings

        policy = build_policy(request.csp_nonce, debug=settings.DEBUG)
        header = CSP_REPORT_HEADER if settings.CSP_REPORT_ONLY else CSP_HEADER
        response.headers[header] = policy
        response.headers.setdefault('Permissions-Policy', PERMISSIONS_POLICY)
        return response
