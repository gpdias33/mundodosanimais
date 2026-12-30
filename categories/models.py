"""Categorias e subcategorias, em até dois níveis (RF-019, RN-010 a RN-013)."""

from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse

from app.html import sanitize_text
from app.text import unique_slug

MAX_DEPTH = 2


class CategoryQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def roots(self):
        return self.filter(parent__isnull=True)


class Category(models.Model):
    """Categoria de conteúdo. Protegida enquanto estiver em uso (RN-012)."""

    parent = models.ForeignKey(
        'self',
        verbose_name='categoria mãe',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='children',
        help_text='Deixe vazio para uma categoria principal. São permitidos dois níveis.',
    )
    name = models.CharField('nome', max_length=80)
    slug = models.SlugField('endereço', max_length=90, blank=True)
    description = models.TextField('descrição', blank=True)
    order = models.PositiveIntegerField(
        'ordem',
        default=0,
        help_text='Menor aparece primeiro no menu.',
    )
    is_active = models.BooleanField(
        'ativa',
        default=True,
        help_text='Desmarque para tirar do menu sem excluir (RN-012).',
    )
    seo_title = models.CharField('título de SEO', max_length=70, blank=True)
    seo_description = models.CharField('descrição de SEO', max_length=160, blank=True)
    created_at = models.DateTimeField('criada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    objects = CategoryQuerySet.as_manager()

    class Meta:
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'
        ordering = ['order', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['parent', 'slug'],
                name='categoria_slug_unico_no_nivel',
            ),
            models.UniqueConstraint(
                fields=['slug'],
                condition=models.Q(parent__isnull=True),
                name='categoria_raiz_slug_unico',
            ),
        ]

    def __str__(self):
        if self.parent_id:
            return f'{self.parent.name} › {self.name}'
        return self.name

    def clean(self):
        super().clean()
        self.description = sanitize_text(self.description)

        if self.parent_id:
            if self.pk and self.parent_id == self.pk:
                raise ValidationError({'parent': 'Uma categoria não pode ser mãe de si mesma.'})
            if self.parent.parent_id:
                raise ValidationError(
                    {'parent': f'São permitidos no máximo {MAX_DEPTH} níveis de categoria.'}
                )
            if self.pk and self.children.exists():
                raise ValidationError(
                    {
                        'parent': 'Esta categoria já tem subcategorias, então não pode virar '
                        'subcategoria de outra.'
                    }
                )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(
                Category,
                self.name,
                instance=self,
                max_length=90,
                scope={'parent': self.parent},
            )
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        """Endereço público: `/categorias/caes/` ou `/categorias/caes/racas/`."""
        if self.parent_id:
            return reverse('subcategory_public_detail', args=[self.parent.slug, self.slug])
        return reverse('category_public_detail', args=[self.slug])

    def get_panel_url(self):
        return reverse('category_detail', args=[self.pk])

    @property
    def meta_title(self):
        return self.seo_title or self.name

    @property
    def meta_description(self):
        from app.seo import DESCRIPTION_LIMIT, shorten

        return self.seo_description or shorten(self.description, DESCRIPTION_LIMIT)

    @property
    def level(self):
        return 2 if self.parent_id else 1

    @property
    def is_in_use(self):
        """Categoria com artigos ou subcategorias não pode ser excluída (RN-012)."""
        return self.children.exists() or self.articles.exists()

    def self_and_descendants(self):
        """A própria categoria e as subcategorias (RN-011)."""
        return Category.objects.filter(models.Q(pk=self.pk) | models.Q(parent_id=self.pk))
