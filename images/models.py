"""Biblioteca de imagens (RF-021).

Toda imagem enviada é conferida pelo conteúdo do arquivo, regravada em WebP sem
metadados e salva com nome gerado pelo sistema (RNF-004, RNF-009). As versões
redimensionadas são geradas no envio e usadas pelo `srcset` nas páginas públicas.
"""

import uuid
from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from PIL import Image, UnidentifiedImageError

from app.html import sanitize_text

# Formatos aceitos no envio, conferidos pelo conteúdo e não pela extensão.
ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}

MAX_UPLOAD_BYTES = 5 * 1024 * 1024

# Maior lado da versão principal e larguras das versões redimensionadas.
MAX_WIDTH = 1600
VARIANT_WIDTHS = (320, 640, 1024, 1600)

WEBP_QUALITY = 82


def validate_image_upload(uploaded):
    """Confere tamanho e formato do arquivo enviado (RF-021)."""
    if uploaded.size > MAX_UPLOAD_BYTES:
        limit = MAX_UPLOAD_BYTES // (1024 * 1024)
        raise ValidationError(
            f'A imagem tem {uploaded.size / (1024 * 1024):.1f} MB e o limite é {limit} MB.'
        )

    uploaded.seek(0)
    try:
        image = Image.open(uploaded)
        image.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError(
            'O arquivo não é uma imagem válida. Envie JPEG, PNG ou WebP.'
        ) from None
    finally:
        uploaded.seek(0)

    if image.format not in ALLOWED_FORMATS:
        raise ValidationError(
            f'Formato {image.format} não aceito. Envie JPEG, PNG ou WebP.'
        )
    return image.format


def upload_path(instance, filename):
    """Nome gerado pelo sistema, separado por ano e mês (RNF-009)."""
    return f'imagens/{uuid.uuid4().hex}.webp'


class MediaImage(models.Model):
    """Imagem da biblioteca. Protegida enquanto estiver em uso."""

    # Sem `width_field`/`height_field`: as dimensões vêm da regravação em WebP,
    # feita no `save`, e não de uma leitura extra do arquivo.
    file = models.ImageField(
        'arquivo',
        upload_to=upload_path,
        help_text='JPEG, PNG ou WebP, até 5 MB. A imagem é regravada em WebP.',
    )
    alt_text = models.CharField(
        'texto alternativo',
        max_length=200,
        help_text='Descreve a imagem para quem não a vê. Obrigatório (RNF-006).',
    )
    caption = models.CharField('legenda', max_length=250, blank=True)
    credit = models.CharField('crédito', max_length=150, blank=True)
    license = models.CharField(
        'licença',
        max_length=150,
        blank=True,
        help_text='Origem e permissão de uso, como "Acervo próprio" ou "Unsplash".',
    )
    width = models.PositiveIntegerField('largura', default=0, editable=False)
    height = models.PositiveIntegerField('altura', default=0, editable=False)
    variants = models.JSONField('versões', default=dict, editable=False)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name='enviada por',
        on_delete=models.PROTECT,
        related_name='uploaded_images',
    )
    created_at = models.DateTimeField('enviada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    class Meta:
        verbose_name = 'imagem'
        verbose_name_plural = 'imagens'
        ordering = ['-created_at']

    def __str__(self):
        return self.alt_text or self.file.name

    def clean(self):
        super().clean()
        self.alt_text = sanitize_text(self.alt_text)
        self.caption = sanitize_text(self.caption)
        self.credit = sanitize_text(self.credit)
        self.license = sanitize_text(self.license)

    def save(self, *args, **kwargs):
        reprocess = self._state.adding or self._file_is_new()
        if reprocess:
            self._rewrite_as_webp()
        super().save(*args, **kwargs)
        if reprocess:
            self._build_variants()
            super().save(update_fields=['variants'])

    def _file_is_new(self):
        """Diz se o arquivo foi trocado nesta gravação."""
        if not self.pk:
            return True
        current = MediaImage.objects.filter(pk=self.pk).values_list('file', flat=True).first()
        return current != self.file.name

    def _rewrite_as_webp(self):
        """Regrava a imagem em WebP, sem metadados e dentro da largura máxima."""
        self.file.open()
        with Image.open(self.file) as image:
            image = image.convert('RGBA' if image.mode in ('RGBA', 'LA', 'P') else 'RGB')
            if image.mode == 'RGBA':
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])
                image = background
            if image.width > MAX_WIDTH:
                image.thumbnail((MAX_WIDTH, MAX_WIDTH * 10), Image.LANCZOS)

            # `Image.new` + `putdata` não carrega EXIF; salvar sem `exif` descarta
            # inclusive a localização de origem (RNF-009).
            clean = Image.new('RGB', image.size)
            clean.putdata(list(image.getdata()))

            buffer = BytesIO()
            clean.save(buffer, format='WEBP', quality=WEBP_QUALITY, method=6)
            self.width, self.height = clean.size

        self.file.close()
        self.file.save(
            f'{uuid.uuid4().hex}.webp',
            ContentFile(buffer.getvalue()),
            save=False,
        )

    def _build_variants(self):
        """Gera as versões redimensionadas e guarda largura e endereço de cada uma."""
        variants = {}
        self.file.open()
        with Image.open(self.file) as image:
            image.load()
            for width in VARIANT_WIDTHS:
                if width > self.width:
                    continue
                copy = image.copy().convert('RGB')
                copy.thumbnail((width, width * 10), Image.LANCZOS)
                buffer = BytesIO()
                copy.save(buffer, format='WEBP', quality=WEBP_QUALITY, method=6)
                name = self.file.storage.save(
                    f'imagens/{uuid.uuid4().hex}-{width}.webp',
                    ContentFile(buffer.getvalue()),
                )
                variants[str(width)] = {
                    'path': name,
                    'url': self.file.storage.url(name),
                    'height': copy.height,
                }
        # O arquivo precisa ficar fechado: no Windows, um descritor aberto impede
        # apagar a imagem depois.
        self.file.close()
        self.variants = variants

    def delete(self, *args, **kwargs):
        """Apaga também as versões redimensionadas."""
        paths = [item['path'] for item in (self.variants or {}).values()]
        storage, name = self.file.storage, self.file.name
        self.file.close()
        super().delete(*args, **kwargs)
        for path in paths:
            storage.delete(path)
        if name:
            storage.delete(name)

    def get_absolute_url(self):
        return reverse('image_detail', args=[self.pk])

    @property
    def srcset(self):
        """Valor pronto para o atributo `srcset` (RNF-004)."""
        items = [f'{item["url"]} {width}w' for width, item in sorted(
            (self.variants or {}).items(), key=lambda pair: int(pair[0])
        )]
        items.append(f'{self.file.url} {self.width}w')
        return ', '.join(items)

    @property
    def usage_count(self):
        """Em quantos artigos a imagem é usada."""
        return self.cover_articles.count() + self.author_photos.count()

    @property
    def is_in_use(self):
        return self.usage_count > 0
