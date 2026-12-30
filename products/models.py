"""Produtos divulgados nos artigos e a ligação entre artigo e produto.

RF-027 a RF-030 e RN-015 a RN-019. O artigo guarda a referência ao cadastro, nunca o
link de afiliado: trocar o link aqui atualiza todos os artigos de uma vez (RN-015).
"""

from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from app.html import sanitize_text
from app.text import unique_slug

# O preço só aparece se a última verificação tiver no máximo 7 dias (RN-019).
PRICE_MAX_AGE_DAYS = 7

# Como o link de produto é marcado para os buscadores (RN-017).
PRODUCT_LINK_REL = 'sponsored nofollow noopener'


class Placement(models.TextChoices):
    IN_TEXT = 'text', 'No texto'
    AT_END = 'end', 'Bloco ao final'


class ProductQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True, marketplace__is_active=True)


class Product(models.Model):
    """Produto divulgado como afiliado. Desativar em vez de excluir."""

    marketplace = models.ForeignKey(
        'marketplaces.Marketplace',
        verbose_name='marketplace',
        on_delete=models.PROTECT,
        related_name='products',
    )
    category = models.ForeignKey(
        'categories.Category',
        verbose_name='categoria',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
    )
    name = models.CharField('nome', max_length=150)
    slug = models.SlugField(
        'referência',
        max_length=160,
        unique=True,
        blank=True,
        help_text='Usada no texto do artigo como [[produto:referencia]].',
    )
    description = models.TextField('descrição', max_length=600, blank=True)
    image = models.ForeignKey(
        'images.MediaImage',
        verbose_name='imagem',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='product_images',
    )
    product_url = models.URLField(
        'endereço do produto',
        max_length=500,
        help_text='Página do produto no marketplace. Somente https.',
    )
    affiliate_url = models.URLField(
        'link de afiliado',
        max_length=500,
        help_text='Link que identifica você como divulgador. Somente https.',
    )
    button_label = models.CharField('texto do botão', max_length=40, default='Ver no marketplace')
    price = models.DecimalField(
        'preço', max_digits=10, decimal_places=2, null=True, blank=True
    )
    currency = models.CharField('moeda', max_length=3, blank=True, default='BRL')
    price_checked_at = models.DateTimeField('preço verificado em', null=True, blank=True)
    notes = models.TextField('observações', blank=True)
    is_active = models.BooleanField(
        'ativo',
        default=True,
        help_text='Desmarque para tirar o card dos artigos sem quebrar o texto (RN-016).',
    )
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'
        ordering = ['name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        self.name = sanitize_text(self.name)
        self.description = sanitize_text(self.description)
        self.notes = sanitize_text(self.notes)

        for field in ('product_url', 'affiliate_url'):
            value = getattr(self, field) or ''
            if value and not value.lower().startswith('https://'):
                raise ValidationError({field: 'Use um endereço https (US-008).'})

        if self.price is not None:
            if not self.currency:
                raise ValidationError({'currency': 'Preço exige a moeda (RF-028).'})
            if not self.price_checked_at:
                raise ValidationError(
                    {'price_checked_at': 'Preço exige a data da última verificação (RF-028).'}
                )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Product, self.name, instance=self, max_length=160)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('product_detail', args=[self.pk])

    # -------------------------------------------------------------------------
    # Exibição
    # -------------------------------------------------------------------------

    @property
    def is_visible(self):
        """Produto inativo, ou de marketplace inativo, não aparece (RN-016)."""
        return self.is_active and self.marketplace.is_active

    @property
    def price_is_fresh(self):
        if not self.price_checked_at:
            return False
        return timezone.now() - self.price_checked_at <= timedelta(days=PRICE_MAX_AGE_DAYS)

    @property
    def shows_price(self):
        """Preço só com permissão do marketplace e verificação recente (RN-019)."""
        return bool(
            self.price is not None
            and self.marketplace.allows_price
            and self.price_is_fresh
        )

    @property
    def disclosure(self):
        """Aviso do card: o próprio do marketplace, quando houver (RF-030)."""
        return self.marketplace.disclosure_text

    def link_for(self, article=None):
        """Endereço do botão, conforme o modo do marketplace (RN-018)."""
        if self.marketplace.uses_redirect:
            path = reverse('product_go', args=[self.slug])
            return f'{path}?artigo={article.pk}' if article else path
        return self.affiliate_url

    @property
    def click_count(self):
        return self.clicks.count()


class ArticleProduct(models.Model):
    """Produto usado em um artigo (RF-029).

    É sincronizado ao salvar o artigo, a partir das marcações `[[produto:slug]]` do
    texto, para que os relatórios saibam onde cada produto aparece.
    """

    article = models.ForeignKey(
        'articles.Article',
        verbose_name='artigo',
        on_delete=models.CASCADE,
        related_name='article_products',
    )
    product = models.ForeignKey(
        Product,
        verbose_name='produto',
        on_delete=models.CASCADE,
        related_name='article_products',
    )
    position = models.PositiveIntegerField('posição', default=0)
    placement = models.CharField(
        'onde aparece',
        max_length=5,
        choices=Placement.choices,
        default=Placement.IN_TEXT,
    )
    created_at = models.DateTimeField('criado em', auto_now_add=True)

    class Meta:
        verbose_name = 'produto do artigo'
        verbose_name_plural = 'produtos do artigo'
        ordering = ['position', 'id']
        constraints = [
            models.UniqueConstraint(
                fields=['article', 'product'], name='produto_unico_por_artigo'
            ),
        ]

    def __str__(self):
        return f'{self.product} em {self.article}'
