"""Testes de tags (RF-019, RF-033)."""

from django.test import TestCase
from django.urls import reverse

from app.testing import create_groups, create_user

from .models import Tag


class TagModelTests(TestCase):
    def test_slug_from_name(self):
        tag = Tag.objects.create(name='Filhotes de Cão')
        self.assertEqual(tag.slug, 'filhotes-de-cao')

    def test_slug_is_unique(self):
        Tag.objects.create(name='Ração')
        second = Tag.objects.create(name='Racao')
        self.assertEqual(second.slug, 'racao-2')

    def test_name_is_unique(self):
        from django.db.utils import IntegrityError

        Tag.objects.create(name='Banho')
        with self.assertRaises(IntegrityError):
            Tag.objects.create(name='Banho')


class TagPanelTests(TestCase):
    """Telas do painel e permissão por perfil."""

    @classmethod
    def setUpTestData(cls):
        create_groups()
        cls.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        cls.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')

    def test_editor_creates_tag(self):
        self.client.force_login(self.editor)
        response = self.client.post(reverse('tag_create'), {'name': 'Castração', 'slug': ''})
        self.assertRedirects(response, reverse('tag_list'))
        self.assertTrue(Tag.objects.filter(slug='castracao').exists())

    def test_writer_only_reads(self):
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('tag_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('tag_create')).status_code, 403)

    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse('tag_list'))
        self.assertIn(reverse('login'), response.url)

    def test_delete_keeps_articles(self):
        from articles.models import Article

        tag = Tag.objects.create(name='Ninhada')
        article = Article.objects.create(title='Como cuidar da ninhada', created_by=self.editor)
        article.tags.add(tag)

        self.client.force_login(self.editor)
        response = self.client.post(reverse('tag_delete', args=[tag.pk]))

        self.assertRedirects(response, reverse('tag_list'))
        self.assertFalse(Tag.objects.filter(pk=tag.pk).exists())
        article.refresh_from_db()
        self.assertEqual(article.tags.count(), 0)

    def test_sanitizes_name(self):
        self.client.force_login(self.editor)
        self.client.post(reverse('tag_create'), {'name': '<b>Gatos</b>', 'slug': ''})
        self.assertEqual(Tag.objects.get(slug='gatos').name, 'Gatos')
