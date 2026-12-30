"""Testes de autores (RF-020)."""

from django.test import TestCase
from django.urls import reverse

from app.testing import create_groups, create_user

from .models import Author


class AuthorModelTests(TestCase):
    def test_slug_from_name(self):
        author = Author.objects.create(name='Ricardo Cardoso')
        self.assertEqual(author.slug, 'ricardo-cardoso')

    def test_bio_is_sanitized(self):
        author = Author(name='Ana', bio='<script>alert(1)</script>Veterinária')
        author.full_clean()
        self.assertEqual(author.bio, 'Veterinária')

    def test_user_is_optional(self):
        author = Author.objects.create(name='Sem conta')
        self.assertIsNone(author.user)


class AuthorPanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        create_groups()
        cls.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        cls.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')

    def test_editor_creates_author(self):
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('author_create'),
            {
                'name': 'Ricardo Cardoso',
                'slug': '',
                'credentials': 'Técnico Veterinário',
                'bio': 'Atua com animais domésticos.',
                'is_active': 'on',
            },
        )
        self.assertRedirects(response, reverse('author_list'))
        author = Author.objects.get(slug='ricardo-cardoso')
        self.assertEqual(author.credentials, 'Técnico Veterinário')

    def test_writer_cannot_create(self):
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('author_create')).status_code, 403)

    def test_writer_can_read(self):
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('author_list')).status_code, 200)

    def test_author_with_articles_is_protected(self):
        from articles.models import Article

        author = Author.objects.create(name='Ana')
        Article.objects.create(title='Gatos e água', created_by=self.editor, author=author)

        self.client.force_login(self.editor)
        response = self.client.post(reverse('author_delete', args=[author.pk]), follow=True)
        self.assertTrue(Author.objects.filter(pk=author.pk).exists())
        self.assertContains(response, 'Desative o autor')

    def test_author_without_articles_is_deleted(self):
        author = Author.objects.create(name='Ana')
        self.client.force_login(self.editor)
        response = self.client.post(reverse('author_delete', args=[author.pk]))
        self.assertRedirects(response, reverse('author_list'))
        self.assertFalse(Author.objects.filter(pk=author.pk).exists())
