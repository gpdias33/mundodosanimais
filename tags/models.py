"""Tags dos artigos (RF-019)."""

from django.db import models
from django.urls import reverse

from app.text import unique_slug


class Tag(models.Model):
    """Palavra-chave livre. Excluir a tag remove só o vínculo (seção 11 do PRD)."""

    name = models.CharField('nome', max_length=50, unique=True)
    slug = models.SlugField('endereço', max_length=60, unique=True, blank=True)
    created_at = models.DateTimeField('criada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    class Meta:
        verbose_name = 'tag'
        verbose_name_plural = 'tags'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Tag, self.name, instance=self, max_length=60)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('tag_public_detail', args=[self.slug])

    def get_panel_url(self):
        return reverse('tag_update', args=[self.pk])

    @property
    def article_count(self):
        return self.articles.count()
