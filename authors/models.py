"""Autores dos artigos (RF-020)."""

from django.conf import settings
from django.db import models
from django.urls import reverse

from app.html import sanitize_text
from app.text import unique_slug


class Author(models.Model):
    """Assinatura pública de um artigo. Pode, ou não, ter conta no sistema."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name='conta no sistema',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='author_profile',
        help_text='Opcional: liga o autor a quem entra no painel.',
    )
    name = models.CharField('nome', max_length=120)
    slug = models.SlugField('endereço', max_length=130, unique=True, blank=True)
    bio = models.TextField('biografia', blank=True)
    photo = models.ForeignKey(
        'images.MediaImage',
        verbose_name='foto',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='author_photos',
    )
    credentials = models.CharField(
        'qualificação',
        max_length=120,
        blank=True,
        help_text='Formação ou registro profissional, como "Técnico Veterinário".',
    )
    is_active = models.BooleanField('ativo', default=True)
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'autor'
        verbose_name_plural = 'autores'
        ordering = ['name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        self.bio = sanitize_text(self.bio)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Author, self.name, instance=self, max_length=130)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('author_public_detail', args=[self.slug])

    def get_panel_url(self):
        return reverse('author_detail', args=[self.pk])

    @property
    def is_in_use(self):
        """Autor com artigos é protegido (seção 11 do PRD)."""
        return self.articles.exists()
