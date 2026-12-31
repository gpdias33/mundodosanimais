"""Testes que envolvem vários apps: páginas base, painel e menu por perfil."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class PublicPagesTests(TestCase):
    """Páginas públicas do layout base."""

    def test_home_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertTemplateUsed(response, 'base.html')

    def test_home_shows_site_name(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Mundo dos Animais')

    def test_unknown_url_returns_404(self):
        response = self.client.get('/nao-existe/')
        self.assertEqual(response.status_code, 404)


class PanelAccessTests(TestCase):
    """O painel exige login (RF-039)."""

    def setUp(self):
        call_command('create_groups', verbosity=0)
        self.user = User.objects.create_user(
            email='pessoa@exemplo.com', password='senha-bem-longa-1', name='Pessoa'
        )

    def test_panel_requires_login(self):
        response = self.client.get(reverse('panel_home'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_panel_loads_for_authenticated_user(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('panel_home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'panel_home.html')
        self.assertTemplateUsed(response, 'base_panel.html')


class PanelMenuByProfileTests(TestCase):
    """Cada perfil vê o menu correto — critério de pronto da E0."""

    def setUp(self):
        call_command('create_groups', verbosity=0)

    def _panel_for(self, group_name):
        user = User.objects.create_user(
            email=f'{group_name.lower()}@exemplo.com', password='senha-bem-longa-1', name=group_name
        )
        user.groups.add(Group.objects.get(name=group_name))
        self.client.force_login(user)
        return self.client.get(reverse('panel_home'))

    def test_writer_menu(self):
        response = self._panel_for('Redator')
        self.assertNotContains(response, 'Configurações')
        self.assertNotContains(response, 'Usuários e grupos')
        self.assertNotContains(response, 'Categorias')

    def test_editor_menu(self):
        response = self._panel_for('Editor')
        self.assertContains(response, 'Categorias')
        self.assertContains(response, 'Autores')
        self.assertNotContains(response, 'Usuários e grupos')

    def test_administrator_menu(self):
        response = self._panel_for('Administrador')
        self.assertContains(response, 'Categorias')
        self.assertContains(response, 'Configurações')
        self.assertContains(response, 'Usuários e grupos')

    def test_administrator_sees_indicators(self):
        response = self._panel_for('Administrador')
        self.assertContains(response, 'Grupos de acesso')
        self.assertContains(response, 'Usuários ativos')

    def test_writer_sees_no_indicators(self):
        response = self._panel_for('Redator')
        self.assertNotContains(response, 'Grupos de acesso')


class SettingsTests(TestCase):
    """Configurações exigidas pelo PRD."""

    def test_timezone_and_language(self):
        from django.conf import settings
        self.assertEqual(settings.TIME_ZONE, 'America/Sao_Paulo')
        self.assertEqual(settings.LANGUAGE_CODE, 'pt-br')
        self.assertTrue(settings.USE_TZ)

    def test_custom_user_model(self):
        from django.conf import settings
        self.assertEqual(settings.AUTH_USER_MODEL, 'authentication.User')

    def test_database_engine_follows_the_setting(self):
        """SQLite no computador, PostgreSQL nos containers (D-20, E6).

        O mesmo código roda nos dois bancos: quem escolhe é `DB_ENGINE`.
        """
        from django.conf import settings

        esperado = {
            'sqlite': 'django.db.backends.sqlite3',
            'postgresql': 'django.db.backends.postgresql',
        }
        self.assertIn(settings.DB_ENGINE, esperado)
        self.assertEqual(
            settings.DATABASES['default']['ENGINE'], esperado[settings.DB_ENGINE]
        )
