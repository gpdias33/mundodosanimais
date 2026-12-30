"""Artigos, fluxo editorial e registro de mudanças (RF-013 a RF-024, RF-033).

O ciclo de vida é o da seção 6 do PRD. A publicação agendada não depende de tarefa
em segundo plano: a visibilidade é decidida na consulta, comparando data e hora
(RN-001, RN-002).
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils import timezone

from app.html import sanitize_body, sanitize_text
from app.text import normalize_search, unique_slug


class Status(models.TextChoices):
    DRAFT = 'draft', 'Rascunho'
    IN_REVIEW = 'in_review', 'Em revisão'
    SCHEDULED = 'scheduled', 'Agendado'
    PUBLISHED = 'published', 'Publicado'
    ARCHIVED = 'archived', 'Arquivado'


class Transition:
    """Uma passagem de status, com o que ela exige (seção 6 do PRD)."""

    def __init__(self, label, *, permission=None, needs_comment=False, needs_publish_at=False,
                 needs_complete=False, by_author=False):
        self.label = label
        # Permissão necessária. `by_author` permite que o próprio redator a faça.
        self.permission = permission
        self.needs_comment = needs_comment
        self.needs_publish_at = needs_publish_at
        self.needs_complete = needs_complete
        self.by_author = by_author


PUBLISH_PERMISSION = 'articles.publish_article'

# Transições permitidas, exatamente as do diagrama da seção 6.
TRANSITIONS = {
    (Status.DRAFT, Status.IN_REVIEW): Transition('Enviar para revisão', by_author=True),
    (Status.IN_REVIEW, Status.DRAFT): Transition(
        'Devolver ao redator', permission=PUBLISH_PERMISSION, needs_comment=True
    ),
    (Status.IN_REVIEW, Status.SCHEDULED): Transition(
        'Aprovar e agendar',
        permission=PUBLISH_PERMISSION,
        needs_publish_at=True,
        needs_complete=True,
    ),
    (Status.IN_REVIEW, Status.PUBLISHED): Transition(
        'Aprovar e publicar', permission=PUBLISH_PERMISSION, needs_complete=True
    ),
    (Status.DRAFT, Status.SCHEDULED): Transition(
        'Agendar',
        permission=PUBLISH_PERMISSION,
        needs_publish_at=True,
        needs_complete=True,
    ),
    (Status.DRAFT, Status.PUBLISHED): Transition(
        'Publicar agora', permission=PUBLISH_PERMISSION, needs_complete=True
    ),
    (Status.SCHEDULED, Status.DRAFT): Transition(
        'Cancelar agendamento', permission=PUBLISH_PERMISSION
    ),
    (Status.SCHEDULED, Status.PUBLISHED): Transition(
        'Publicar agora', permission=PUBLISH_PERMISSION, needs_complete=True
    ),
    (Status.PUBLISHED, Status.ARCHIVED): Transition('Arquivar', permission=PUBLISH_PERMISSION),
    (Status.ARCHIVED, Status.DRAFT): Transition('Reabrir', permission=PUBLISH_PERMISSION),
}


class ArticleQuerySet(models.QuerySet):
    def public(self, now=None):
        """Publicados e agendados cuja data já chegou (RN-001, RN-002)."""
        now = now or timezone.now()
        return self.filter(
            models.Q(status=Status.PUBLISHED)
            | models.Q(status=Status.SCHEDULED, publish_at__lte=now)
        )

    def by_writer(self, user):
        return self.filter(created_by=user)

    def editable_by(self, user):
        """O redator edita só os próprios artigos em rascunho (RN-003)."""
        if user.has_perm(PUBLISH_PERMISSION):
            return self.all()
        return self.filter(created_by=user, status=Status.DRAFT)


class Article(models.Model):
    """Artigo do blog, do rascunho ao arquivamento."""

    title = models.CharField('título', max_length=160)
    slug = models.SlugField(
        'endereço',
        max_length=180,
        unique=True,
        blank=True,
        help_text=(
            'Gerado do título. Ao mudar depois de publicado, o endereço antigo passa '
            'a redirecionar para o novo (RF-038).'
        ),
    )
    summary = models.TextField(
        'resumo',
        max_length=400,
        blank=True,
        help_text='Aparece nas listagens e vira a descrição de SEO quando ela está vazia.',
    )
    body = models.TextField('conteúdo', blank=True)
    cover = models.ForeignKey(
        'images.MediaImage',
        verbose_name='imagem de destaque',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='cover_articles',
    )
    author = models.ForeignKey(
        'authors.Author',
        verbose_name='autor',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='articles',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name='criado por',
        on_delete=models.PROTECT,
        related_name='created_articles',
    )
    category = models.ForeignKey(
        'categories.Category',
        verbose_name='categoria',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='articles',
        help_text='Uma só, podendo ser uma subcategoria (RN-010).',
    )
    tags = models.ManyToManyField(
        'tags.Tag',
        verbose_name='tags',
        blank=True,
        related_name='articles',
    )
    status = models.CharField(
        'situação',
        max_length=12,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    publish_at = models.DateTimeField(
        'publicar em',
        null=True,
        blank=True,
        help_text='Horário de Brasília. Obrigatório para agendar ou publicar (RF-016).',
    )
    content_updated_at = models.DateTimeField(
        'revisão relevante em',
        null=True,
        blank=True,
        help_text='Só muda quando o editor marca a revisão como relevante (RN-007).',
    )
    is_featured = models.BooleanField('em destaque', default=False)
    featured_order = models.PositiveIntegerField(
        'ordem do destaque',
        null=True,
        blank=True,
        help_text='Menor aparece primeiro.',
    )
    is_sensitive = models.BooleanField(
        'tema sensível',
        default=False,
        help_text='Saúde, alimentação, comportamento ou manejo. Exige fonte e revisor (RN-006).',
    )
    reviewer_name = models.CharField('revisor', max_length=120, blank=True)
    reviewer_credentials = models.CharField(
        'qualificação do revisor',
        max_length=120,
        blank=True,
        help_text='Como "Técnico Veterinário".',
    )
    related = models.ManyToManyField(
        'self',
        verbose_name='artigos relacionados',
        blank=True,
        symmetrical=False,
        related_name='related_to',
        help_text='Até 4 artigos escolhidos à mão (RF-005).',
    )
    replacement = models.ForeignKey(
        'self',
        verbose_name='artigo substituto',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replaces',
        help_text='Usado ao arquivar: a URL antiga passa a redirecionar para ele (RN-008).',
    )
    search_title = models.CharField(
        'título normalizado', max_length=200, editable=False, blank=True
    )
    search_text = models.TextField('texto normalizado', editable=False, blank=True)
    seo_title = models.CharField('título de SEO', max_length=70, blank=True)
    seo_description = models.CharField('descrição de SEO', max_length=160, blank=True)
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        verbose_name = 'artigo'
        verbose_name_plural = 'artigos'
        ordering = ['-publish_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'publish_at'], name='artigo_status_data'),
            models.Index(fields=['category', 'publish_at'], name='artigo_categoria_data'),
        ]
        permissions = [
            ('publish_article', 'Pode aprovar, devolver, agendar, publicar e arquivar artigos'),
            ('feature_article', 'Pode marcar e ordenar artigos em destaque'),
            ('preview_article', 'Pode pré-visualizar artigos não publicados'),
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Endereço como estava no banco: usado para saber se um redirecionamento
        # aponta para este mesmo artigo (RN-014).
        self._loaded_slug = self.slug if self.pk else ''

    def __str__(self):
        return self.title

    # -------------------------------------------------------------------------
    # Gravação
    # -------------------------------------------------------------------------

    def clean(self):
        super().clean()
        self.title = sanitize_text(self.title)
        self.summary = sanitize_text(self.summary)
        self.body = sanitize_body(self.body)

        if self.status in (Status.SCHEDULED, Status.PUBLISHED) and not self.publish_at:
            raise ValidationError(
                {'publish_at': 'Agendado ou publicado exige a data de publicação (RF-016).'}
            )
        if self.featured_order is not None and not self.is_featured:
            raise ValidationError(
                {'featured_order': 'A ordem só vale para artigos em destaque (RF-022).'}
            )
        if self.replacement_id and self.replacement_id == self.pk:
            raise ValidationError(
                {'replacement': 'Um artigo não pode substituir a si mesmo.'}
            )

        self._check_reserved_slug()

    def _check_reserved_slug(self):
        """Endereço reservado por um redirecionamento não serve (RN-014)."""
        from pages.models import Redirect, normalize_path

        if not self.slug:
            return
        path = normalize_path(reverse('article_public_detail', args=[self.slug]))
        current = (
            normalize_path(reverse('article_public_detail', args=[self._loaded_slug]))
            if self._loaded_slug
            else ''
        )
        if Redirect.objects.filter(old_path=path).exclude(new_path=current).exists():
            raise ValidationError(
                {
                    'slug': 'Este endereço está reservado por um redirecionamento de '
                    'outro conteúdo. Escolha outro.'
                }
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(Article, self.title, instance=self, max_length=180)
        self.search_title = normalize_search(self.title)[:200]
        self.search_text = normalize_search(f'{self.title} {self.summary} {self.body}')
        super().save(*args, **kwargs)
        # A partir daqui, o endereço gravado é este: um redirecionamento que aponte
        # para ele é o próprio histórico do artigo, não reserva de outro conteúdo.
        self._loaded_slug = self.slug

    def get_absolute_url(self):
        """Endereço público do artigo (seção 9 do PRD)."""
        return reverse('article_public_detail', args=[self.slug])

    def get_panel_url(self):
        return reverse('article_detail', args=[self.pk])

    # -------------------------------------------------------------------------
    # Situação e visibilidade
    # -------------------------------------------------------------------------

    @property
    def meta_title(self):
        """Título de SEO; sem preenchimento manual, vem do título (RF-034)."""
        return self.seo_title or self.title

    @property
    def meta_description(self):
        """Descrição de SEO; sem preenchimento manual, vem do resumo (RF-034)."""
        from app.seo import DESCRIPTION_LIMIT, shorten

        return self.seo_description or shorten(self.summary, DESCRIPTION_LIMIT)

    @property
    def is_public(self):
        """Publicado, ou agendado com a data já alcançada (RN-001)."""
        if self.status == Status.PUBLISHED:
            return True
        return bool(
            self.status == Status.SCHEDULED
            and self.publish_at
            and self.publish_at <= timezone.now()
        )

    @property
    def is_locked_for_writer(self):
        """Durante a revisão, o artigo fica bloqueado para o redator (RN-003)."""
        return self.status != Status.DRAFT

    def missing_requirements(self):
        """O que ainda falta para sair do rascunho (RN-005, RN-006)."""
        missing = []
        if not self.title:
            missing.append('título')
        if not self.slug:
            missing.append('endereço')
        if not self.summary:
            missing.append('resumo')
        if not self.body:
            missing.append('conteúdo')
        if not self.category_id:
            missing.append('categoria')
        if not self.author_id:
            missing.append('autor')
        if not self.cover_id:
            missing.append('imagem de destaque')
        elif not self.cover.alt_text:
            missing.append('texto alternativo da imagem de destaque')

        if self.is_sensitive:
            if not self.sources.exists():
                missing.append('ao menos uma fonte (tema sensível)')
            if not self.reviewer_name or not self.reviewer_credentials:
                missing.append('revisor com nome e qualificação (tema sensível)')

        return missing

    def available_transitions(self, user):
        """Transições que este usuário pode fazer a partir da situação atual."""
        available = {}
        for (origin, target), transition in TRANSITIONS.items():
            if origin != self.status:
                continue
            if self._user_may(user, transition):
                available[target] = transition
        return available

    def _user_may(self, user, transition):
        """Quem tem a permissão pode sempre; `by_author`, só o dono do artigo."""
        if transition.permission and user.has_perm(transition.permission):
            return True
        if transition.by_author:
            return self.created_by_id == user.pk
        return not transition.permission

    def transition_to(self, status, user, comment='', publish_at=None, relevant_update=False):
        """Muda a situação, validando a regra e registrando o evento (RF-024).

        Devolve o `ArticleEvent` criado. Levanta `ValidationError` quando a
        transição não existe, falta permissão ou falta algum requisito.
        """
        transition = TRANSITIONS.get((self.status, status))
        if transition is None:
            raise ValidationError(
                f'Não é possível ir de "{self.get_status_display()}" para '
                f'"{Status(status).label}".'
            )
        if not self._user_may(user, transition):
            raise ValidationError('Seu perfil não pode fazer esta mudança.')

        comment = sanitize_text(comment)
        if transition.needs_comment and not comment:
            raise ValidationError('O comentário é obrigatório ao devolver o artigo (RF-018).')

        if transition.needs_publish_at:
            if not publish_at:
                raise ValidationError('Informe a data e a hora da publicação (RF-016).')
            if publish_at <= timezone.now():
                raise ValidationError('Para agendar, a data precisa estar no futuro.')
            self.publish_at = publish_at
        elif status == Status.PUBLISHED:
            self.publish_at = publish_at or self.publish_at or timezone.now()

        if transition.needs_complete:
            missing = self.missing_requirements()
            if missing:
                raise ValidationError(
                    'Falta preencher: ' + ', '.join(missing) + '.'
                )

        if relevant_update and status == Status.PUBLISHED:
            self.content_updated_at = timezone.now()

        previous = self.status
        self.status = status
        self.save()

        return ArticleEvent.objects.create(
            article=self,
            user=user,
            from_status=previous,
            to_status=status,
            comment=comment,
        )

    def record_slug_change(self, user, old_slug):
        """Registra a troca de endereço e cria o 301 (RF-024, RF-038).

        O redirecionamento só é criado quando o artigo já era público: endereço de
        rascunho nunca esteve no ar.
        """
        if old_slug == self.slug:
            return None

        if self.status in (Status.PUBLISHED, Status.SCHEDULED, Status.ARCHIVED):
            from pages.models import record_move

            record_move(
                reverse('article_public_detail', args=[old_slug]),
                self.get_absolute_url(),
            )

        return ArticleEvent.objects.create(
            article=self,
            user=user,
            old_slug=old_slug,
            new_slug=self.slug,
        )

    @property
    def last_return_comment(self):
        """Último comentário de devolução, mostrado ao redator (RF-018)."""
        event = (
            self.events.filter(to_status=Status.DRAFT, from_status=Status.IN_REVIEW)
            .exclude(comment='')
            .first()
        )
        return event.comment if event else ''


class ArticleSource(models.Model):
    """Fonte citada por um artigo de tema sensível (RF-023, RN-006)."""

    article = models.ForeignKey(
        Article,
        verbose_name='artigo',
        on_delete=models.CASCADE,
        related_name='sources',
    )
    title = models.CharField('título', max_length=200)
    url = models.URLField('endereço', max_length=500, blank=True)
    publisher = models.CharField('publicado por', max_length=150, blank=True)
    accessed_at = models.DateField('consultada em', null=True, blank=True)
    created_at = models.DateTimeField('criada em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizada em', auto_now=True)

    class Meta:
        verbose_name = 'fonte'
        verbose_name_plural = 'fontes'
        ordering = ['id']

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        self.title = sanitize_text(self.title)
        self.publisher = sanitize_text(self.publisher)


class ArticleEvent(models.Model):
    """Registro de quem mudou a situação ou o endereço, e quando (RF-024).

    A tabela é só de inclusão: eventos não são editados nem excluídos.
    """

    article = models.ForeignKey(
        Article,
        verbose_name='artigo',
        on_delete=models.CASCADE,
        related_name='events',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name='usuário',
        on_delete=models.PROTECT,
        related_name='article_events',
    )
    from_status = models.CharField('de', max_length=12, choices=Status.choices, blank=True)
    to_status = models.CharField('para', max_length=12, choices=Status.choices, blank=True)
    old_slug = models.SlugField('endereço antigo', max_length=180, blank=True)
    new_slug = models.SlugField('endereço novo', max_length=180, blank=True)
    comment = models.TextField('comentário', blank=True)
    created_at = models.DateTimeField('em', auto_now_add=True)

    class Meta:
        verbose_name = 'evento do artigo'
        verbose_name_plural = 'eventos do artigo'
        ordering = ['-created_at', '-id']

    def __str__(self):
        if self.to_status:
            return (
                f'{self.article}: {self.get_from_status_display()} → '
                f'{self.get_to_status_display()}'
            )
        return f'{self.article}: {self.old_slug} → {self.new_slug}'

    @property
    def is_slug_change(self):
        return bool(self.new_slug)
