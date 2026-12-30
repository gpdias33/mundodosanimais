"""Testes das páginas institucionais e das configurações (RF-008, RF-042)."""

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from app.testing import create_groups, create_user

from .models import REQUIRED_SLUGS, Page, SiteSetting


class PageModelTests(TestCase):
    def test_slug_from_title(self):
        page = Page.objects.create(title='Política de Privacidade')
        self.assertEqual(page.slug, 'politica-de-privacidade')

    def test_body_is_sanitized(self):
        page = Page(title='Sobre', body='<p>Oi</p><script>alert(1)</script>')
        page.full_clean()
        self.assertNotIn('script', page.body)

    def test_contact_page_points_to_the_form(self):
        page = Page.objects.create(title='Contato', slug='contato')
        self.assertEqual(page.get_absolute_url(), reverse('contact'))


class PagePanelTests(TestCase):
    def setUp(self):
        cache.clear()
        create_groups()
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')

    def test_administrator_creates_a_page(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('page_create'),
            {
                'title': 'Sobre',
                'slug': '',
                'body': '<p>Quem somos.</p>',
                'is_published': 'on',
                'show_in_footer': 'on',
                'order': 0,
                'seo_title': '',
                'seo_description': '',
            },
        )
        self.assertRedirects(response, reverse('page_list'))
        self.assertTrue(Page.objects.filter(slug='sobre').exists())

    def test_editor_cannot_manage_pages(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('page_list')).status_code, 403)

    def test_required_pages_are_created_as_drafts(self):
        self.client.force_login(self.administrator)
        response = self.client.post(reverse('page_create_required'))
        self.assertRedirects(response, reverse('page_list'))
        self.assertEqual(Page.objects.count(), len(REQUIRED_SLUGS))
        self.assertFalse(Page.objects.filter(is_published=True).exists())

    def test_required_pages_command_is_idempotent(self):
        self.client.force_login(self.administrator)
        self.client.post(reverse('page_create_required'))
        self.client.post(reverse('page_create_required'))
        self.assertEqual(Page.objects.count(), len(REQUIRED_SLUGS))


class SiteSettingPanelTests(TestCase):
    def setUp(self):
        cache.clear()
        create_groups()
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')

    def test_administrator_edits_the_settings(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('site_setting'),
            {
                'site_name': 'Mundo dos Animais',
                'tagline': 'Cuidado animal com informação confiável.',
                'contact_email': 'contato@mundodosanimais.blog',
                'facebook_url': '',
                'instagram_url': 'https://instagram.com/mundodosanimais',
                'youtube_url': '',
                'x_url': '',
                'commercial_disclosure': 'Aviso comercial.',
                'sensitive_notice': 'Procure um profissional habilitado.',
                'privacy_notice': 'Usamos seus dados apenas para responder.',
            },
        )
        self.assertRedirects(response, reverse('site_setting'))
        setting = SiteSetting.load()
        self.assertEqual(setting.contact_email, 'contato@mundodosanimais.blog')

    def test_editor_cannot_open_the_settings(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('site_setting')).status_code, 403)
