"""Texto: slug único e normalização para busca.

A busca grava o texto já normalizado junto com o artigo, sem acentos e em
minúsculas, para funcionar igual no SQLite e no PostgreSQL (seção 10 do PRD).
"""

import re
import unicodedata

from django.utils.html import strip_tags
from django.utils.text import slugify

SPACES = re.compile(r'\s+')


def strip_accents(value):
    """Remove os acentos, mantendo as letras."""
    normalized = unicodedata.normalize('NFKD', value or '')
    return ''.join(char for char in normalized if not unicodedata.combining(char))


def normalize_search(value):
    """Prepara um texto para busca: sem HTML, sem acentos e em minúsculas."""
    text = strip_tags(value or '').replace('&nbsp;', ' ')
    text = strip_accents(text).lower()
    return SPACES.sub(' ', text).strip()


def unique_slug(model, value, instance=None, field='slug', max_length=200, scope=None):
    """Devolve um slug legível e único, derivado de `value` (RF-033).

    `scope` restringe a verificação de unicidade, usado pelas categorias, cujo slug
    é único dentro do mesmo nível.
    """
    base = slugify(strip_accents(value))[:max_length] or 'item'
    candidate = base
    counter = 2

    queryset = model._default_manager.all()
    if scope:
        queryset = queryset.filter(**scope)
    if instance is not None and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    suffix_room = max_length - len(base)
    while queryset.filter(**{field: candidate}).exists():
        suffix = f'-{counter}'
        if suffix_room < len(suffix):
            candidate = f'{base[:max_length - len(suffix)]}{suffix}'
        else:
            candidate = f'{base}{suffix}'
        counter += 1

    return candidate
