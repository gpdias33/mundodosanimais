"""Produto dentro do texto do artigo (RF-029, RF-030, RN-016).

O editor grava uma marcação `[[produto:referencia]]` no corpo. Na exibição, ela é
trocada pelo card do produto; produto inativo some sem deixar espaço vazio nem link
quebrado. O aviso de link comercial entra antes do primeiro card.
"""

import re

from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

from .models import ArticleProduct, Placement, Product

MARKER = re.compile(r'\[\[\s*produto\s*:\s*([a-z0-9][a-z0-9-]*)\s*\]\]', re.IGNORECASE)

# Marcação sozinha em um parágrafo: o card substitui o parágrafo inteiro, para não
# ficar um bloco dentro de <p>.
MARKER_PARAGRAPH = re.compile(
    r'<p>\s*\[\[\s*produto\s*:\s*([a-z0-9][a-z0-9-]*)\s*\]\]\s*</p>', re.IGNORECASE
)


def marked_slugs(body):
    """Referências citadas no texto, na ordem e sem repetir."""
    found = []
    for match in MARKER.finditer(body or ''):
        slug = match.group(1).lower()
        if slug not in found:
            found.append(slug)
    return found


def sync_article_products(article, end_products=None):
    """Mantém `ArticleProduct` igual ao que o artigo usa (seção 11 do PRD).

    O que está no texto vira `IN_TEXT`; o que o editor escolheu para o bloco final
    vira `AT_END`. O que saiu de ambos é removido — o produto em si não é tocado.
    """
    slugs = marked_slugs(article.body)
    in_text = {
        product.slug: product
        for product in Product.objects.filter(slug__in=slugs)
    }

    keep = []
    for position, slug in enumerate(slugs):
        product = in_text.get(slug)
        if product is None:
            continue
        ArticleProduct.objects.update_or_create(
            article=article,
            product=product,
            defaults={'position': position, 'placement': Placement.IN_TEXT},
        )
        keep.append(product.pk)

    if end_products is not None:
        for position, product in enumerate(end_products):
            if product.pk in keep:
                # Já está no texto: não repete no bloco final.
                continue
            ArticleProduct.objects.update_or_create(
                article=article,
                product=product,
                defaults={'position': position, 'placement': Placement.AT_END},
            )
            keep.append(product.pk)

        article.article_products.exclude(product_id__in=keep).delete()
    else:
        article.article_products.filter(placement=Placement.IN_TEXT).exclude(
            product_id__in=keep
        ).delete()


def card_context(product, article, disclosure, with_notice=False):
    """Contexto de um card de produto, com o link já resolvido (RN-018)."""
    return {
        'product': product,
        'article': article,
        'link': product.link_for(article),
        'disclosure': product.disclosure or disclosure,
        'show_notice': with_notice,
    }


def card_html(product, article, disclosure, with_notice=False):
    """HTML de um card de produto."""
    return render_to_string(
        'components/_product_card.html',
        card_context(product, article, disclosure, with_notice),
    )


def render_article(article, disclosure=''):
    """Devolve o corpo com os cards e os cards do bloco final (RF-029, RF-030).

    Faz as duas coisas de uma vez para consultar os produtos uma única vez por
    página (RNF-003).
    """
    body, rendered_any = _render_body(article, disclosure)
    end_cards = end_block_cards(article, disclosure, first_is_new=not rendered_any)
    return body, end_cards


def render_body(article, disclosure=''):
    """Só o corpo com os cards. Atalho para quem não precisa do bloco final."""
    return _render_body(article, disclosure)[0]


def _render_body(article, disclosure=''):
    """Troca as marcações pelo card do produto e diz se algum card entrou.

    `disclosure` é o aviso padrão de link comercial, usado quando o marketplace não
    tem um próprio.
    """
    body = article.body or ''
    if not body or '[[' not in body:
        return mark_safe(body), False

    slugs = marked_slugs(body)
    products = {
        product.slug: product
        for product in Product.objects.filter(slug__in=slugs).select_related(
            'marketplace', 'image'
        )
    }

    state = {'first': True}

    def replace(match):
        product = products.get(match.group(1).lower())
        # Produto inexistente ou fora do ar: a marcação some (RN-016).
        if product is None or not product.is_visible:
            return ''
        html = card_html(product, article, disclosure, with_notice=state['first'])
        state['first'] = False
        return html

    body = MARKER_PARAGRAPH.sub(replace, body)
    body = MARKER.sub(replace, body)
    return mark_safe(body), not state['first']


def end_block_cards(article, disclosure='', first_is_new=True):
    """Cards do bloco final, só com produtos visíveis (RN-016).

    `first_is_new` indica que nenhum card apareceu antes no artigo, então este leva o
    aviso de link comercial (RF-030).
    """
    cards = []
    items = (
        article.article_products.filter(placement=Placement.AT_END)
        .select_related('product', 'product__marketplace', 'product__image')
        .order_by('position', 'id')
    )
    for item in items:
        if not item.product.is_visible:
            continue
        cards.append(
            card_context(
                item.product, article, disclosure, with_notice=first_is_new and not cards
            )
        )
    return cards
