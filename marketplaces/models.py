"""Marketplaces de destino dos links de produtos (RF-026).

Cada marketplace tem as próprias regras: alguns aceitam link direto, outros exigem
redirecionamento, e nem todos permitem exibir preço fora da plataforma (RN-018,
RN-019). O cadastro guarda essas regras em um lugar só.
"""

from django.db import models
from django.urls import reverse

from app.html import sanitize_text
from app.text import unique_slug


class LinkMode(models.TextChoices):
    DIRECT = 'direct', 'Link direto'
    REDIRECT = 'redirect', 'Redirecionamento interno'


class Marketplace(models.Model):
    """Loja de destino. Protegida enquanto tiver produtos (seção 11 do PRD)."""

    name = models.CharField('nome', max_length=80, unique=True)
    slug = models.SlugField('endereço', max_length=90, unique=True, blank=True)
    link_mode = models.CharField(
        'modo de link',
        max_length=10,
        choices=LinkMode.choices,
        default=LinkMode.DIRECT,
        help_text=(
            'O padrão é o link direto, com o clique registrado em paralelo. Use o '
            'redirecionamento só se as regras do marketplace permitirem (RN-018).'
        ),
    )
    allows_price = models.BooleanField(
        'permite exibir preço',
        default=False,
        help_text='Marque apenas se as regras do marketplace autorizarem (RN-019).',
    )
    disclosure_text = models.CharField(
        'aviso próprio',
        max_length=250,
        blank=True,
        help_text='Opcional: substitui o aviso padrão de link comercial nos cards.',
    )
    is_active = models.BooleanField('ativo', default=True)
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'marketplace'
        verbose_name_plural = 'marketplaces'
        ordering = ['name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        self.name = sanitize_text(self.name)
        self.disclosure_text = sanitize_text(self.disclosure_text)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Marketplace, self.name, instance=self, max_length=90)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('marketplace_update', args=[self.pk])

    @property
    def uses_redirect(self):
        return self.link_mode == LinkMode.REDIRECT

    @property
    def is_in_use(self):
        return self.products.exists()
