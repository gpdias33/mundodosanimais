"""Peças visuais vindas do Design System (seção 9 do PRD).

As ilustrações de categoria ficam em `app/static/images/categorias/<slug>.png`,
copiadas do Design System. Categoria sem ilustração cai no enfeite neutro, sem
quebrar a tela nem exigir cadastro.
"""

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static

register = template.Library()

# Cores pastel do Design System, para o círculo atrás da ilustração.
SURFACES = ('surface-blue', 'surface-orange', 'surface-purple', 'surface-green')


@register.simple_tag
def category_illustration(slug):
    """Endereço da ilustração da categoria, ou vazio quando não existe."""
    if not slug:
        return ''
    path = f'images/categorias/{slug}.png'
    return static(path) if finders.find(path) else ''


@register.simple_tag
def surface_class(index):
    """Alterna as superfícies pastel na ordem em que as categorias aparecem."""
    try:
        position = int(index)
    except (TypeError, ValueError):
        position = 0
    return SURFACES[position % len(SURFACES)]
