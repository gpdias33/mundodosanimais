"""Testes do núcleo editorial: transições, permissões e visibilidade.

Cobre o diagrama da seção 6 do PRD por inteiro — tanto as passagens permitidas
quanto as proibidas — e as permissões de cada perfil (RF-013 a RF-024, RNF-015).
"""

import shutil
import tempfile
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.testing import create_groups, create_image, create_user
from authors.models import Author
from categories.models import Category
from tags.models import Tag

from .models import TRANSITIONS, Article, ArticleEvent, ArticleSource, Status

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-artigos-')

ALL_STATUSES = [status for status, _ in Status.choices]


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class EditorialTestCase(TestCase):
    """Base com os três perfis e um artigo pronto para publicar."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        create_groups()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        create_groups()
        self.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')
        self.other_writer = create_user('outro@exemplo.com', 'Outro Redator', group='Redator')
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')

        self.category = Category.objects.create(name='Cães')
        self.author = Author.objects.create(name='Ana', credentials='Veterinária')
        self.image = create_image(self.editor, alt_text='Cão no gramado')

    def make_article(self, status=Status.DRAFT, complete=True, created_by=None, **extra):
        """Cria um artigo, por padrão com tudo o que o RN-005 exige."""
        fields = {
            'title': 'Como escolher a ração',
            'created_by': created_by or self.writer,
            'status': status,
        }
        if complete:
            fields.update(
                summary='Um guia curto para escolher a ração certa.',
                body='<p>Texto do artigo.</p>',
                category=self.category,
                author=self.author,
                cover=self.image,
            )
        if status in (Status.SCHEDULED, Status.PUBLISHED):
            fields.setdefault('publish_at', timezone.now() + timedelta(days=1))
        fields.update(extra)
        return Article.objects.create(**fields)


class ArticleModelTests(EditorialTestCase):
    """Gravação, slug, busca e saneamento."""

    def test_draft_only_needs_a_title(self):
        article = Article.objects.create(title='Só o título', created_by=self.writer)
        self.assertEqual(article.status, Status.DRAFT)
        self.assertEqual(article.slug, 'so-o-titulo')

    def test_slug_is_unique(self):
        self.make_article()
        second = self.make_article()
        self.assertEqual(second.slug, 'como-escolher-a-racao-2')

    def test_search_fields_are_normalized(self):
        article = self.make_article()
        self.assertEqual(article.search_title, 'como escolher a racao')
        self.assertIn('texto do artigo', article.search_text)
        self.assertNotIn('<p>', article.search_text)

    def test_dangerous_html_is_removed_on_save(self):
        """Código perigoso colado no editor é removido ao salvar (US-005)."""
        article = Article(
            title='Com script',
            created_by=self.writer,
            body='<p>Oi</p><script>alert(1)</script><img src="x" onerror="alert(1)">',
        )
        article.full_clean(exclude=['created_by'])
        self.assertNotIn('script', article.body)
        self.assertNotIn('onerror', article.body)

    def test_allowed_embed_is_kept(self):
        article = Article(
            title='Com vídeo',
            created_by=self.writer,
            body='<iframe src="https://www.youtube.com/embed/abc"></iframe>',
        )
        article.full_clean(exclude=['created_by'])
        self.assertIn('youtube.com/embed/abc', article.body)

    def test_embed_from_another_source_is_dropped(self):
        article = Article(
            title='Com vídeo de fora',
            created_by=self.writer,
            body='<iframe src="https://exemplo.com/video"></iframe>',
        )
        article.full_clean(exclude=['created_by'])
        self.assertNotIn('iframe', article.body)

    def test_scheduled_without_date_is_invalid(self):
        article = self.make_article(status=Status.SCHEDULED)
        article.publish_at = None
        with self.assertRaises(ValidationError) as error:
            article.full_clean(exclude=['created_by'])
        self.assertIn('publish_at', error.exception.message_dict)

    def test_featured_order_without_featured_is_invalid(self):
        article = self.make_article(featured_order=1)
        with self.assertRaises(ValidationError):
            article.full_clean(exclude=['created_by'])


class MissingRequirementsTests(EditorialTestCase):
    """O que falta para sair do rascunho (RN-005, RN-006)."""

    def test_complete_article_has_nothing_missing(self):
        self.assertEqual(self.make_article().missing_requirements(), [])

    def test_incomplete_article_lists_what_is_missing(self):
        article = self.make_article(complete=False)
        missing = article.missing_requirements()
        for item in ('resumo', 'conteúdo', 'categoria', 'autor', 'imagem de destaque'):
            self.assertIn(item, missing)

    def test_cover_without_alt_text_is_missing(self):
        self.image.alt_text = ''
        self.image.save(update_fields=['alt_text'])
        article = self.make_article()
        self.assertIn('texto alternativo da imagem de destaque', article.missing_requirements())

    def test_sensitive_requires_source_and_reviewer(self):
        article = self.make_article(is_sensitive=True)
        missing = article.missing_requirements()
        self.assertIn('ao menos uma fonte (tema sensível)', missing)
        self.assertIn('revisor com nome e qualificação (tema sensível)', missing)

    def test_sensitive_with_source_and_reviewer_is_complete(self):
        article = self.make_article(
            is_sensitive=True,
            reviewer_name='Ricardo Cardoso',
            reviewer_credentials='Técnico Veterinário',
        )
        ArticleSource.objects.create(article=article, title='Manual do MAPA')
        self.assertEqual(article.missing_requirements(), [])


class TransitionTests(EditorialTestCase):
    """Todas as transições do diagrama, permitidas e proibidas."""

    def test_writer_sends_own_draft_to_review(self):
        article = self.make_article()
        event = article.transition_to(Status.IN_REVIEW, self.writer)
        article.refresh_from_db()
        self.assertEqual(article.status, Status.IN_REVIEW)
        self.assertEqual(event.from_status, Status.DRAFT)
        self.assertEqual(event.to_status, Status.IN_REVIEW)

    def test_writer_cannot_publish(self):
        article = self.make_article()
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.PUBLISHED, self.writer)
        self.assertIn('perfil', str(error.exception))

    def test_writer_cannot_schedule(self):
        article = self.make_article()
        with self.assertRaises(ValidationError):
            article.transition_to(
                Status.SCHEDULED, self.writer, publish_at=timezone.now() + timedelta(days=1)
            )

    def test_writer_cannot_return_an_article(self):
        article = self.make_article(status=Status.IN_REVIEW)
        with self.assertRaises(ValidationError):
            article.transition_to(Status.DRAFT, self.writer, comment='devolvendo')

    def test_writer_cannot_send_someone_elses_draft(self):
        article = self.make_article(created_by=self.other_writer)
        with self.assertRaises(ValidationError):
            article.transition_to(Status.IN_REVIEW, self.writer)

    def test_editor_returns_with_comment(self):
        article = self.make_article(status=Status.IN_REVIEW)
        event = article.transition_to(
            Status.DRAFT, self.editor, comment='Falta citar a fonte do item 2.'
        )
        article.refresh_from_db()
        self.assertEqual(article.status, Status.DRAFT)
        self.assertEqual(event.comment, 'Falta citar a fonte do item 2.')
        self.assertEqual(article.last_return_comment, 'Falta citar a fonte do item 2.')

    def test_return_without_comment_is_blocked(self):
        article = self.make_article(status=Status.IN_REVIEW)
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.DRAFT, self.editor)
        self.assertIn('comentário é obrigatório', str(error.exception))

    def test_editor_publishes_from_draft(self):
        """Editor e Administrador publicam direto do rascunho (RN-004)."""
        article = self.make_article()
        article.transition_to(Status.PUBLISHED, self.editor)
        article.refresh_from_db()
        self.assertEqual(article.status, Status.PUBLISHED)
        self.assertIsNotNone(article.publish_at)
        self.assertTrue(article.is_public)

    def test_administrator_publishes_too(self):
        article = self.make_article()
        article.transition_to(Status.PUBLISHED, self.administrator)
        self.assertEqual(article.status, Status.PUBLISHED)

    def test_editor_schedules_with_future_date(self):
        article = self.make_article()
        when = timezone.now() + timedelta(days=2)
        article.transition_to(Status.SCHEDULED, self.editor, publish_at=when)
        article.refresh_from_db()
        self.assertEqual(article.status, Status.SCHEDULED)
        self.assertEqual(article.publish_at, when)

    def test_schedule_requires_a_date(self):
        article = self.make_article()
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.SCHEDULED, self.editor)
        self.assertIn('data e a hora', str(error.exception))

    def test_schedule_in_the_past_is_blocked(self):
        article = self.make_article()
        with self.assertRaises(ValidationError) as error:
            article.transition_to(
                Status.SCHEDULED, self.editor, publish_at=timezone.now() - timedelta(hours=1)
            )
        self.assertIn('futuro', str(error.exception))

    def test_incomplete_article_is_not_published(self):
        """Artigo incompleto não é publicado, e a tela lista o que falta (US-006)."""
        article = self.make_article(complete=False)
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.PUBLISHED, self.editor)
        self.assertIn('Falta preencher', str(error.exception))
        self.assertIn('categoria', str(error.exception))
        article.refresh_from_db()
        self.assertEqual(article.status, Status.DRAFT)

    def test_sensitive_without_source_is_not_published(self):
        article = self.make_article(
            is_sensitive=True,
            reviewer_name='Ricardo Cardoso',
            reviewer_credentials='Técnico Veterinário',
        )
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.PUBLISHED, self.editor)
        self.assertIn('fonte', str(error.exception))

    def test_sensitive_without_reviewer_is_not_published(self):
        article = self.make_article(is_sensitive=True)
        ArticleSource.objects.create(article=article, title='Manual do MAPA')
        with self.assertRaises(ValidationError) as error:
            article.transition_to(Status.PUBLISHED, self.editor)
        self.assertIn('revisor', str(error.exception))

    def test_in_review_to_scheduled(self):
        article = self.make_article(status=Status.IN_REVIEW)
        article.transition_to(
            Status.SCHEDULED, self.editor, publish_at=timezone.now() + timedelta(days=1)
        )
        self.assertEqual(article.status, Status.SCHEDULED)

    def test_in_review_to_published(self):
        article = self.make_article(status=Status.IN_REVIEW)
        article.transition_to(Status.PUBLISHED, self.editor)
        self.assertEqual(article.status, Status.PUBLISHED)

    def test_cancel_schedule(self):
        article = self.make_article(status=Status.SCHEDULED)
        article.transition_to(Status.DRAFT, self.editor)
        self.assertEqual(article.status, Status.DRAFT)

    def test_scheduled_to_published(self):
        article = self.make_article(status=Status.SCHEDULED)
        article.transition_to(Status.PUBLISHED, self.editor)
        self.assertEqual(article.status, Status.PUBLISHED)

    def test_archive_and_reopen(self):
        article = self.make_article(status=Status.PUBLISHED)
        article.transition_to(Status.ARCHIVED, self.editor)
        self.assertEqual(article.status, Status.ARCHIVED)
        self.assertFalse(article.is_public)

        article.transition_to(Status.DRAFT, self.editor)
        self.assertEqual(article.status, Status.DRAFT)

    def test_every_pair_outside_the_diagram_is_blocked(self):
        """Nenhuma passagem fora do diagrama da seção 6 é aceita."""
        for origin in ALL_STATUSES:
            for target in ALL_STATUSES:
                if origin == target or (origin, target) in TRANSITIONS:
                    continue
                with self.subTest(origin=origin, target=target):
                    article = self.make_article(status=origin)
                    with self.assertRaises(ValidationError):
                        article.transition_to(
                            target,
                            self.administrator,
                            comment='qualquer',
                            publish_at=timezone.now() + timedelta(days=1),
                        )
                    article.delete()

    def test_available_transitions_by_profile(self):
        article = self.make_article(status=Status.IN_REVIEW)
        self.assertEqual(set(article.available_transitions(self.writer)), set())
        self.assertEqual(
            set(article.available_transitions(self.editor)),
            {Status.DRAFT, Status.SCHEDULED, Status.PUBLISHED},
        )

    def test_relevant_update_sets_the_date(self):
        """A data de atualização só muda quando o editor marca (RN-007)."""
        article = self.make_article()
        article.transition_to(Status.PUBLISHED, self.editor)
        self.assertIsNone(article.content_updated_at)

        article.transition_to(Status.ARCHIVED, self.editor)
        article.transition_to(Status.DRAFT, self.editor)
        article.transition_to(Status.PUBLISHED, self.editor, relevant_update=True)
        self.assertIsNotNone(article.content_updated_at)


class VisibilityTests(EditorialTestCase):
    """Quem é público e quando (RN-001, RN-002)."""

    def test_published_is_public(self):
        article = self.make_article(status=Status.PUBLISHED, publish_at=timezone.now())
        self.assertTrue(article.is_public)
        self.assertIn(article, Article.objects.public())

    def test_scheduled_in_the_future_is_not_public(self):
        article = self.make_article(status=Status.SCHEDULED)
        self.assertFalse(article.is_public)
        self.assertNotIn(article, Article.objects.public())

    def test_scheduled_becomes_public_when_the_time_arrives(self):
        """Agendado para 8h fica público às 8h, sem ação manual (US-006)."""
        when = timezone.now() + timedelta(hours=1)
        article = self.make_article(status=Status.SCHEDULED, publish_at=when)
        self.assertFalse(article.is_public)

        later = when + timedelta(minutes=1)
        self.assertIn(article, Article.objects.public(now=later))

    def test_draft_in_review_and_archived_are_not_public(self):
        for status in (Status.DRAFT, Status.IN_REVIEW, Status.ARCHIVED):
            with self.subTest(status=status):
                article = self.make_article(status=status)
                self.assertFalse(article.is_public)
                self.assertNotIn(article, Article.objects.public())
                article.delete()

    def test_editable_by(self):
        own_draft = self.make_article()
        own_review = self.make_article(status=Status.IN_REVIEW)
        other = self.make_article(created_by=self.other_writer)

        editable = Article.objects.editable_by(self.writer)
        self.assertIn(own_draft, editable)
        self.assertNotIn(own_review, editable)
        self.assertNotIn(other, editable)

        self.assertEqual(Article.objects.editable_by(self.editor).count(), 3)


class ArticleEventTests(EditorialTestCase):
    """Registro de quem mudou o quê (RF-024)."""

    def test_each_status_change_is_recorded(self):
        article = self.make_article()
        article.transition_to(Status.IN_REVIEW, self.writer)
        article.transition_to(Status.DRAFT, self.editor, comment='Ajuste o título.')
        article.transition_to(Status.PUBLISHED, self.editor)

        events = list(article.events.order_by('id'))
        self.assertEqual(len(events), 3)
        self.assertEqual([event.user for event in events], [self.writer, self.editor, self.editor])
        self.assertEqual(events[-1].to_status, Status.PUBLISHED)

    def test_slug_change_is_recorded(self):
        article = self.make_article()
        old_slug = article.slug
        article.slug = 'racao-ideal'
        article.save()
        event = article.record_slug_change(self.editor, old_slug)

        self.assertEqual(event.old_slug, old_slug)
        self.assertEqual(event.new_slug, 'racao-ideal')
        self.assertTrue(event.is_slug_change)

    def test_same_slug_records_nothing(self):
        article = self.make_article()
        self.assertIsNone(article.record_slug_change(self.editor, article.slug))
        self.assertEqual(ArticleEvent.objects.count(), 0)


class PanelFlowTests(EditorialTestCase):
    """O critério de pronto da E1: do rascunho ao agendado, só pelo painel."""

    def test_draft_to_scheduled_through_the_panel(self):
        # 1. O redator cria o rascunho só com o título.
        self.client.force_login(self.writer)
        response = self.client.post(
            reverse('article_create'), {'title': 'Como escolher a ração'}
        )
        article = Article.objects.get()
        self.assertRedirects(response, reverse('article_update', args=[article.pk]))
        self.assertEqual(article.status, Status.DRAFT)

        # 2. O redator completa o artigo e envia para revisão.
        response = self.client.post(
            reverse('article_update', args=[article.pk]),
            {
                'title': 'Como escolher a ração',
                'slug': article.slug,
                'summary': 'Guia curto para escolher a ração certa.',
                'body': '<p>Primeiro, confira a idade do animal.</p>',
                'category': self.category.pk,
                'author': self.author.pk,
                'cover': self.image.pk,
                'reviewer_name': '',
                'reviewer_credentials': '',
                'seo_title': '',
                'seo_description': '',
                'fontes-TOTAL_FORMS': '1',
                'fontes-INITIAL_FORMS': '0',
                'fontes-MIN_NUM_FORMS': '0',
                'fontes-MAX_NUM_FORMS': '1000',
                'fontes-0-title': '',
                'fontes-0-url': '',
                'fontes-0-publisher': '',
                'fontes-0-accessed_at': '',
            },
        )
        self.assertRedirects(response, reverse('article_detail', args=[article.pk]))

        response = self.client.post(
            reverse('article_transition', args=[article.pk]),
            {'to_status': Status.IN_REVIEW, 'comment': '', 'publish_at': ''},
        )
        article.refresh_from_db()
        self.assertEqual(article.status, Status.IN_REVIEW)

        # 3. O editor agenda para o futuro.
        self.client.force_login(self.editor)
        when = (timezone.localtime() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
        response = self.client.post(
            reverse('article_transition', args=[article.pk]),
            {'to_status': Status.SCHEDULED, 'publish_at': when, 'comment': ''},
            follow=True,
        )
        article.refresh_from_db()
        self.assertEqual(article.status, Status.SCHEDULED)
        self.assertContains(response, 'Agendado')
        self.assertEqual(article.events.count(), 2)

    def test_panel_shows_what_is_missing(self):
        article = self.make_article(complete=False)
        self.client.force_login(self.editor)
        response = self.client.get(reverse('article_detail', args=[article.pk]))
        self.assertContains(response, 'Falta preencher')
        self.assertContains(response, 'categoria')

    def test_transition_error_comes_back_as_a_message(self):
        article = self.make_article(complete=False)
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('article_transition', args=[article.pk]),
            {'to_status': Status.PUBLISHED, 'comment': '', 'publish_at': ''},
            follow=True,
        )
        self.assertContains(response, 'Falta preencher')
        article.refresh_from_db()
        self.assertEqual(article.status, Status.DRAFT)

    def test_sources_are_saved_with_the_article(self):
        article = self.make_article(is_sensitive=True)
        self.client.force_login(self.editor)
        self.client.post(
            reverse('article_update', args=[article.pk]),
            {
                'title': article.title,
                'slug': article.slug,
                'summary': article.summary,
                'body': article.body,
                'category': self.category.pk,
                'author': self.author.pk,
                'cover': self.image.pk,
                'is_sensitive': 'on',
                'reviewer_name': 'Ricardo Cardoso',
                'reviewer_credentials': 'Técnico Veterinário',
                'seo_title': '',
                'seo_description': '',
                'fontes-TOTAL_FORMS': '1',
                'fontes-INITIAL_FORMS': '0',
                'fontes-MIN_NUM_FORMS': '0',
                'fontes-MAX_NUM_FORMS': '1000',
                'fontes-0-title': 'Manual do MAPA',
                'fontes-0-url': 'https://www.gov.br/agricultura/',
                'fontes-0-publisher': 'MAPA',
                'fontes-0-accessed_at': '2026-12-01',
            },
        )
        article.refresh_from_db()
        self.assertEqual(article.sources.count(), 1)
        self.assertEqual(article.missing_requirements(), [])

    def test_slug_change_in_the_panel_is_recorded(self):
        article = self.make_article()
        self.client.force_login(self.editor)
        self.client.post(
            reverse('article_update', args=[article.pk]),
            {
                'title': article.title,
                'slug': 'racao-ideal-para-caes',
                'summary': article.summary,
                'body': article.body,
                'category': self.category.pk,
                'author': self.author.pk,
                'cover': self.image.pk,
                'reviewer_name': '',
                'reviewer_credentials': '',
                'seo_title': '',
                'seo_description': '',
                'fontes-TOTAL_FORMS': '1',
                'fontes-INITIAL_FORMS': '0',
                'fontes-MIN_NUM_FORMS': '0',
                'fontes-MAX_NUM_FORMS': '1000',
                'fontes-0-title': '',
                'fontes-0-url': '',
                'fontes-0-publisher': '',
                'fontes-0-accessed_at': '',
            },
        )
        article.refresh_from_db()
        self.assertEqual(article.slug, 'racao-ideal-para-caes')
        self.assertTrue(article.events.filter(new_slug='racao-ideal-para-caes').exists())


class PanelPermissionTests(EditorialTestCase):
    """Permissões verificadas no servidor, não só escondidas no menu (US-011)."""

    def test_writer_sees_only_own_articles(self):
        mine = self.make_article()
        theirs = self.make_article(created_by=self.other_writer, title='Outro artigo')

        self.client.force_login(self.writer)
        response = self.client.get(reverse('article_list'))
        self.assertContains(response, mine.title)
        self.assertNotContains(response, theirs.title)

    def test_writer_gets_403_on_someone_elses_article(self):
        """Abrir pela URL o artigo de outro redator responde 403 (US-005)."""
        theirs = self.make_article(created_by=self.other_writer)
        self.client.force_login(self.writer)
        self.assertEqual(
            self.client.get(reverse('article_detail', args=[theirs.pk])).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse('article_update', args=[theirs.pk])).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse('article_preview', args=[theirs.pk])).status_code, 403
        )

    def test_writer_cannot_edit_own_article_in_review(self):
        """Durante a revisão, o artigo fica bloqueado para o redator (RN-003)."""
        article = self.make_article(status=Status.IN_REVIEW)
        self.client.force_login(self.writer)
        self.assertEqual(
            self.client.get(reverse('article_update', args=[article.pk])).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse('article_detail', args=[article.pk])).status_code, 200
        )

    def test_editor_edits_any_article(self):
        article = self.make_article(status=Status.IN_REVIEW)
        self.client.force_login(self.editor)
        self.assertEqual(
            self.client.get(reverse('article_update', args=[article.pk])).status_code, 200
        )

    def test_writer_has_no_featured_fields(self):
        self.client.force_login(self.writer)
        response = self.client.get(reverse('article_create'))
        self.assertNotIn('is_featured', response.context['form'].fields)

    def test_editor_has_featured_fields(self):
        self.client.force_login(self.editor)
        response = self.client.get(reverse('article_create'))
        self.assertIn('is_featured', response.context['form'].fields)

    def test_writer_cannot_open_the_featured_screen(self):
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('article_featured')).status_code, 403)

    def test_writer_cannot_archive(self):
        article = self.make_article(status=Status.PUBLISHED)
        self.client.force_login(self.writer)
        response = self.client.post(reverse('article_archive', args=[article.pk]))
        self.assertEqual(response.status_code, 403)
        article.refresh_from_db()
        self.assertEqual(article.status, Status.PUBLISHED)

    def test_preview_requires_login(self):
        article = self.make_article()
        response = self.client.get(reverse('article_preview', args=[article.pk]))
        self.assertIn(reverse('login'), response.url)

    def test_preview_shows_the_article(self):
        """A pré-visualização mostra o artigo como será publicado (US-005)."""
        article = self.make_article()
        self.client.force_login(self.writer)
        response = self.client.get(reverse('article_preview', args=[article.pk]))
        self.assertContains(response, article.title)
        self.assertContains(response, 'Texto do artigo')

    def test_preview_of_sensitive_shows_the_warning(self):
        article = self.make_article(
            is_sensitive=True,
            reviewer_name='Ricardo Cardoso',
            reviewer_credentials='Técnico Veterinário',
        )
        self.client.force_login(self.editor)
        response = self.client.get(reverse('article_preview', args=[article.pk]))
        self.assertContains(response, 'médico-veterinário')
        self.assertContains(response, 'Ricardo Cardoso')


class ArchiveAndFeatureTests(EditorialTestCase):
    """Arquivamento com substituto (RN-008) e destaques (RF-022)."""

    def test_archive_with_replacement(self):
        article = self.make_article(status=Status.PUBLISHED, publish_at=timezone.now())
        replacement = self.make_article(
            status=Status.PUBLISHED, publish_at=timezone.now(), title='Versão nova'
        )

        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('article_archive', args=[article.pk]), {'replacement': replacement.pk}
        )
        self.assertRedirects(response, reverse('article_detail', args=[article.pk]))

        article.refresh_from_db()
        self.assertEqual(article.status, Status.ARCHIVED)
        self.assertEqual(article.replacement, replacement)

    def test_archive_without_replacement(self):
        article = self.make_article(status=Status.PUBLISHED, publish_at=timezone.now())
        self.client.force_login(self.editor)
        self.client.post(reverse('article_archive', args=[article.pk]), {'replacement': ''})
        article.refresh_from_db()
        self.assertEqual(article.status, Status.ARCHIVED)
        self.assertIsNone(article.replacement)

    def test_articles_are_not_deleted_from_the_panel(self):
        """RN-009: não existe rota de exclusão de artigo."""
        from django.urls import NoReverseMatch

        with self.assertRaises(NoReverseMatch):
            reverse('article_delete', args=[1])

    def test_editor_features_and_orders(self):
        first = self.make_article(status=Status.PUBLISHED, publish_at=timezone.now())
        second = self.make_article(
            status=Status.PUBLISHED, publish_at=timezone.now(), title='Outro'
        )

        self.client.force_login(self.editor)
        self.client.post(reverse('article_featured'), {'destacar': [first.pk, second.pk]})
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertTrue(first.is_featured)
        self.assertTrue(second.is_featured)

        self.client.post(
            reverse('article_featured'),
            {f'ordem-{first.pk}': '2', f'ordem-{second.pk}': '1'},
        )
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(first.featured_order, 2)
        self.assertEqual(second.featured_order, 1)

        self.client.post(reverse('article_featured'), {'remover': [first.pk]})
        first.refresh_from_db()
        self.assertFalse(first.is_featured)
        self.assertIsNone(first.featured_order)

    def test_only_public_articles_can_be_featured(self):
        draft = self.make_article()
        self.client.force_login(self.editor)
        self.client.post(reverse('article_featured'), {'destacar': [draft.pk]})
        draft.refresh_from_db()
        self.assertFalse(draft.is_featured)


class ArticleFilterTests(EditorialTestCase):
    """Filtros e busca da listagem (RF-013)."""

    def setUp(self):
        super().setUp()
        self.published = self.make_article(
            status=Status.PUBLISHED, publish_at=timezone.now(), title='Ração para filhotes'
        )
        self.draft = self.make_article(
            title='Banho em gatos',
            summary='Como dar banho sem estresse.',
            body='<p>Comece pelas patas.</p>',
        )
        self.client.force_login(self.editor)

    def test_filter_by_status(self):
        response = self.client.get(reverse('article_list'), {'status': Status.DRAFT})
        self.assertContains(response, self.draft.title)
        self.assertNotContains(response, self.published.title)

    def test_filter_by_category(self):
        other = Category.objects.create(name='Gatos')
        self.draft.category = other
        self.draft.save()
        response = self.client.get(reverse('article_list'), {'categoria': other.pk})
        self.assertContains(response, self.draft.title)
        self.assertNotContains(response, self.published.title)

    def test_search_ignores_accents(self):
        response = self.client.get(reverse('article_list'), {'q': 'racao'})
        self.assertContains(response, self.published.title)
        self.assertNotContains(response, self.draft.title)

    def test_tags_are_optional(self):
        tag = Tag.objects.create(name='Filhotes')
        self.draft.tags.add(tag)
        self.assertEqual(self.draft.tags.count(), 1)
