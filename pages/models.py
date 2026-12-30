"""Páginas institucionais, configurações gerais e redirecionamentos.

RF-008 (páginas), RF-042 (configurações) e RF-038 com RN-014 (redirecionamentos).
"""

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse

from app.html import sanitize_body, sanitize_text
from app.text import unique_slug

SETTINGS_CACHE_KEY = 'site-setting'
SETTINGS_CACHE_SECONDS = 300

# Páginas que o rodapé e o menu esperam encontrar (seção 9 do PRD).
REQUIRED_SLUGS = ('sobre', 'contato', 'anuncie', 'privacidade', 'cookies', 'termos')


class PageQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Page(models.Model):
    """Página institucional, editável no painel (RF-008)."""

    title = models.CharField('título', max_length=120)
    slug = models.SlugField('endereço', max_length=140, unique=True, blank=True)
    body = models.TextField('conteúdo', blank=True)
    is_published = models.BooleanField(
        'publicada',
        default=True,
        help_text='Desmarque para tirar do ar sem excluir.',
    )
    show_in_footer = models.BooleanField('aparece no rodapé', default=True)
    order = models.PositiveIntegerField('ordem no rodapé', default=0)
    seo_title = models.CharField('título de SEO', max_length=70, blank=True)
    seo_description = models.CharField('descrição de SEO', max_length=160, blank=True)
    created_at = models.DateTimeField('criada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    objects = PageQuerySet.as_manager()

    class Meta:
        verbose_name = 'página'
        verbose_name_plural = 'páginas'
        ordering = ['order', 'title']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._loaded_slug = self.slug if self.pk else ''
        self._was_published = self.is_published if self.pk else False

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        self.title = sanitize_text(self.title)
        self.body = sanitize_body(self.body)
        self._check_reserved_slug()

    def _check_reserved_slug(self):
        """Endereço reservado por um redirecionamento não serve (RN-014)."""
        if not self.slug:
            return
        path = normalize_path(f'/{self.slug}/')
        current = normalize_path(f'/{self._loaded_slug}/') if self._loaded_slug else ''
        if Redirect.objects.filter(old_path=path).exclude(new_path=current).exists():
            raise ValidationError(
                {
                    'slug': 'Este endereço está reservado por um redirecionamento de '
                    'outro conteúdo. Escolha outro.'
                }
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Page, self.title, instance=self, max_length=140)

        moved = self._loaded_slug and self._loaded_slug != self.slug and self._was_published
        old_path = f'/{self._loaded_slug}/' if moved else ''

        super().save(*args, **kwargs)

        if moved:
            record_move(old_path, self.get_absolute_url())

        self._loaded_slug = self.slug
        self._was_published = self.is_published

    @property
    def meta_title(self):
        return self.seo_title or self.title

    @property
    def meta_description(self):
        from app.seo import DESCRIPTION_LIMIT, shorten

        return self.seo_description or shorten(self.body, DESCRIPTION_LIMIT)

    def get_absolute_url(self):
        if self.slug == 'contato':
            return reverse('contact')
        return reverse('page_public_detail', args=[self.slug])


class SiteSetting(models.Model):
    """Configurações gerais do site, em registro único (RF-042).

    Use sempre `SiteSetting.load()`: ele devolve o registro existente, cria o
    primeiro quando falta e guarda o resultado no cache.
    """

    site_name = models.CharField('nome do site', max_length=80, default='Mundo dos Animais')
    tagline = models.CharField(
        'frase de apoio',
        max_length=160,
        blank=True,
        default='Conteúdo confiável sobre cuidado e bem-estar animal.',
    )
    logo = models.ForeignKey(
        'images.MediaImage',
        verbose_name='logotipo',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='+',
        help_text='Opcional: sem logotipo, vale o do Design System.',
    )
    contact_email = models.EmailField('e-mail de contato', blank=True)
    facebook_url = models.URLField('Facebook', max_length=200, blank=True)
    instagram_url = models.URLField('Instagram', max_length=200, blank=True)
    youtube_url = models.URLField('YouTube', max_length=200, blank=True)
    x_url = models.URLField('X', max_length=200, blank=True)
    commercial_disclosure = models.TextField(
        'aviso de link comercial',
        blank=True,
        default=(
            'Alguns links neste site são comerciais. Se você comprar por eles, podemos '
            'receber uma comissão, sem custo adicional para você.'
        ),
        help_text='Exibido no rodapé e antes do primeiro produto de um artigo (RF-030).',
    )
    sensitive_notice = models.TextField(
        'aviso de tema sensível',
        blank=True,
        default=(
            'Em caso de dúvida sobre o seu animal, procure um médico-veterinário ou '
            'profissional habilitado.'
        ),
        help_text='Exibido nos artigos marcados como tema sensível (RN-006).',
    )
    privacy_notice = models.TextField(
        'aviso de privacidade do formulário',
        blank=True,
        default=(
            'Usamos seus dados apenas para responder a esta mensagem. '
            'Veja a Política de Privacidade.'
        ),
    )
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    class Meta:
        verbose_name = 'configuração do site'
        verbose_name_plural = 'configurações do site'

    def __str__(self):
        return self.site_name

    def clean(self):
        super().clean()
        if SiteSetting.objects.exclude(pk=self.pk).exists():
            raise ValidationError('Já existe um registro de configurações. Edite o existente.')
        self.site_name = sanitize_text(self.site_name)
        self.tagline = sanitize_text(self.tagline)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        cache.delete(SETTINGS_CACHE_KEY)

    @classmethod
    def load(cls):
        """Devolve as configurações, criando o registro inicial se preciso."""
        setting = cache.get(SETTINGS_CACHE_KEY)
        if setting is None:
            setting = cls.objects.first() or cls.objects.create()
            cache.set(SETTINGS_CACHE_KEY, setting, SETTINGS_CACHE_SECONDS)
        return setting

    @property
    def social_links(self):
        """Redes preenchidas, prontas para o rodapé."""
        return [
            (label, url)
            for label, url in (
                ('Facebook', self.facebook_url),
                ('Instagram', self.instagram_url),
                ('YouTube', self.youtube_url),
                ('X', self.x_url),
            )
            if url
        ]


class RedirectQuerySet(models.QuerySet):
    def for_path(self, path):
        return self.filter(old_path=path).first()


class Redirect(models.Model):
    """Endereço antigo que passa a apontar para o novo, com 301 (RF-038).

    Criado sozinho quando muda o slug de um conteúdo já público. Um endereço
    reservado aqui não pode ser usado por outro conteúdo, e os redirecionamentos
    nunca formam cadeia: ao mudar o destino, os antigos são reapontados (RN-014).
    """

    old_path = models.CharField('endereço antigo', max_length=255, unique=True)
    new_path = models.CharField('endereço novo', max_length=255)
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    objects = RedirectQuerySet.as_manager()

    class Meta:
        verbose_name = 'redirecionamento'
        verbose_name_plural = 'redirecionamentos'
        ordering = ['old_path']

    def __str__(self):
        return f'{self.old_path} → {self.new_path}'

    def clean(self):
        super().clean()
        self.old_path = normalize_path(self.old_path)
        self.new_path = normalize_path(self.new_path)
        if self.old_path == self.new_path:
            raise ValidationError(
                {'new_path': 'O endereço novo precisa ser diferente do antigo.'}
            )

    def save(self, *args, **kwargs):
        self.old_path = normalize_path(self.old_path)
        self.new_path = normalize_path(self.new_path)
        super().save(*args, **kwargs)


def normalize_path(path):
    """Garante um caminho começando e terminando com barra."""
    path = (path or '').strip()
    if not path.startswith('/'):
        path = f'/{path}'
    if not path.endswith('/'):
        path = f'{path}/'
    return path


def path_is_reserved(path, exclude_pk=None):
    """Diz se o endereço já está reservado por um redirecionamento (RN-014)."""
    queryset = Redirect.objects.filter(old_path=normalize_path(path))
    if exclude_pk:
        queryset = queryset.exclude(pk=exclude_pk)
    return queryset.exists()


def record_move(old_path, new_path):
    """Registra a mudança de endereço, sem criar cadeias (RN-014).

    Além do par novo, tudo o que apontava para o endereço antigo passa a apontar
    direto para o novo. Se o endereço novo já era um antigo de alguém, aquele
    registro é removido: ele voltou a existir.
    """
    old_path = normalize_path(old_path)
    new_path = normalize_path(new_path)
    if old_path == new_path:
        return None

    Redirect.objects.filter(old_path=new_path).delete()
    Redirect.objects.filter(new_path=old_path).update(new_path=new_path)

    redirect, _ = Redirect.objects.update_or_create(
        old_path=old_path, defaults={'new_path': new_path}
    )
    return redirect
