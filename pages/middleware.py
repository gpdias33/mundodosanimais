"""Redirecionamento de endereços antigos (RF-038).

Só entra em ação quando nada mais respondeu: se a resposta é 404, procuramos o
endereço na tabela de redirecionamentos e devolvemos 301. Assim o custo é zero nas
páginas que existem.
"""

from django.http import HttpResponsePermanentRedirect

from .models import Redirect, normalize_path


class RedirectFallbackMiddleware:
    """Converte 404 em 301 quando o endereço antigo está registrado."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if response.status_code != 404:
            return response

        redirect = Redirect.objects.for_path(normalize_path(request.path))
        if redirect is None:
            return response

        destination = redirect.new_path
        if request.META.get('QUERY_STRING'):
            destination = f'{destination}?{request.META["QUERY_STRING"]}'
        return HttpResponsePermanentRedirect(destination)
