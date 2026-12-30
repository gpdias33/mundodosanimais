"""Registro de cliques em links de produtos (RF-031, RN-018, RN-024).

Dois caminhos, conforme o marketplace:

- **link direto** (padrão): o botão leva ao marketplace, e a página avisa o servidor
  em paralelo, por um POST curto. Se o aviso falhar, o leitor chega ao destino do
  mesmo jeito (US-009).
- **redirecionamento interno**: o botão passa por aqui, o clique é registrado e o
  leitor segue para o marketplace. Também aqui uma falha no registro não segura a
  navegação.
"""

import logging

from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.views import View

from analytics.services import register_click
from articles.models import Article

from .models import Product

logger = logging.getLogger(__name__)


def _article_from(request, key='artigo'):
    """Artigo de origem informado pela página, quando existir."""
    raw = request.POST.get(key) or request.GET.get(key) or ''
    if not raw.isdigit():
        return None
    return Article.objects.filter(pk=int(raw)).first()


class ProductGoView(View):
    """Redirecionamento interno para o marketplace (RN-018)."""

    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug)
        if not product.is_visible:
            # Produto fora do ar: manda para a página do produto no marketplace.
            return HttpResponseRedirect(product.product_url)

        register_click(request, product, _article_from(request))
        return HttpResponseRedirect(product.affiliate_url)


class ProductClickView(View):
    """Aviso de clique vindo da página, para os links diretos (RN-018)."""

    def post(self, request):
        product = Product.objects.filter(slug=request.POST.get('produto', '')).first()
        if product is None or not product.is_visible:
            # Resposta vazia: o leitor já está indo para o marketplace.
            return HttpResponse(status=204)

        register_click(request, product, _article_from(request))
        return HttpResponse(status=204)
