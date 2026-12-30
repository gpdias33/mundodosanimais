"""Testes do formulário de contato (RF-009, RNF-011, US-004)."""

from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from app.testing import create_groups, create_user
from pages.models import Page, SiteSetting

from .models import ContactMessage, Status

VALID = {
    'name': 'Marina Souza',
    'email': 'marina@exemplo.com',
    'subject': 'Dúvida sobre ração',
    'message': 'Meu cão tem 4 meses. Qual ração vocês indicam?',
    'site': '',
}


class ContactFormTests(TestCase):
    def setUp(self):
        cache.clear()
        setting = SiteSetting.load()
        setting.contact_email = 'contato@exemplo.com'
        setting.save()

    def test_form_page_opens(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mensagem')

    def test_valid_message_is_saved_and_confirmed(self):
        response = self.client.post(reverse('contact'), VALID)
        self.assertRedirects(response, reverse('contact_done'))

        message = ContactMessage.objects.get()
        self.assertEqual(message.name, 'Marina Souza')
        self.assertEqual(message.status, Status.NEW)

    def test_confirmation_is_another_url(self):
        """Recarregar a confirmação não reenvia a mensagem (US-004)."""
        self.client.post(reverse('contact'), VALID)
        self.client.get(reverse('contact_done'))
        self.client.get(reverse('contact_done'))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_required_fields(self):
        response = self.client.post(reverse('contact'), {'name': '', 'email': '', 'message': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        form = response.context['form']
        for field in ('name', 'email', 'message'):
            self.assertIn(field, form.errors)

    def test_error_keeps_what_was_typed(self):
        """O erro aparece junto do campo e preserva o que foi digitado (US-004)."""
        response = self.client.post(
            reverse('contact'), {**VALID, 'email': 'nao-e-email'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Marina Souza')
        self.assertIn('email', response.context['form'].errors)

    def test_notification_email_is_sent(self):
        self.client.post(reverse('contact'), VALID)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['contato@exemplo.com'])
        self.assertIn('Marina Souza', mail.outbox[0].body)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_message_survives_an_email_failure(self):
        """Se o aviso por e-mail falhar, a mensagem continua salva (US-004)."""
        with self.settings(EMAIL_HOST='', EMAIL_BACKEND='app.testing.BrokenEmailBackend'):
            response = self.client.post(reverse('contact'), VALID)
        self.assertRedirects(response, reverse('contact_done'))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_honeypot_blocks_robots(self):
        response = self.client.post(reverse('contact'), {**VALID, 'site': 'http://spam'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_message_is_sanitized(self):
        self.client.post(
            reverse('contact'), {**VALID, 'message': '<script>alert(1)</script>Olá'}
        )
        self.assertEqual(ContactMessage.objects.get().message, 'Olá')

    def test_limit_of_five_per_hour(self):
        """No máximo 5 envios por hora por origem (RNF-011)."""
        for index in range(5):
            response = self.client.post(
                reverse('contact'), {**VALID, 'subject': f'Mensagem {index}'}
            )
            self.assertRedirects(response, reverse('contact_done'))

        response = self.client.post(reverse('contact'), VALID)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'muitas mensagens')
        self.assertEqual(ContactMessage.objects.count(), 5)

    def test_form_shows_the_privacy_notice(self):
        Page.objects.create(title='Política de Privacidade', slug='privacidade')
        response = self.client.get(reverse('contact'))
        self.assertContains(response, 'Política de Privacidade')
        self.assertContains(response, 'Usamos seus dados apenas para responder')


class ContactPanelTests(TestCase):
    """Mensagens no painel, restritas ao Administrador."""

    def setUp(self):
        cache.clear()
        create_groups()
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.message = ContactMessage.objects.create(
            name='Marina', email='marina@exemplo.com', message='Olá'
        )

    def test_administrator_reads_messages(self):
        self.client.force_login(self.administrator)
        response = self.client.get(reverse('contact_message_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Marina')

    def test_editor_cannot_read_messages(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('contact_message_list')).status_code, 403)

    def test_anonymous_is_sent_to_login(self):
        response = self.client.get(reverse('contact_message_list'))
        self.assertIn(reverse('login'), response.url)

    def test_status_can_be_changed(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('contact_message_status', args=[self.message.pk]),
            {'status': Status.DONE},
        )
        self.assertRedirects(
            response, reverse('contact_message_detail', args=[self.message.pk])
        )
        self.message.refresh_from_db()
        self.assertEqual(self.message.status, Status.DONE)
