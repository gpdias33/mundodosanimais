"""Testes do usuário próprio, dos grupos e do acesso (RF-012, RF-043)."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core import mail
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import GROUP_ADMINISTRATOR, GROUP_EDITOR, GROUP_WRITER

User = get_user_model()

SENHA = 'senha-bem-longa-1'


class UserModelTests(TestCase):
    """Modelo de usuário próprio."""

    def test_create_user_normalizes_email(self):
        user = User.objects.create_user(email='Pessoa@Exemplo.COM', password=SENHA, name='Pessoa')
        self.assertEqual(user.email, 'pessoa@exemplo.com')
        self.assertTrue(user.check_password(SENHA))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)

    def test_email_is_required(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password=SENHA, name='Pessoa')

    def test_name_is_required(self):
        with self.assertRaises(ValidationError):
            User.objects.create_user(email='pessoa@exemplo.com', password=SENHA, name='')

    def test_email_is_unique(self):
        User.objects.create_user(email='pessoa@exemplo.com', password=SENHA, name='Pessoa')
        with self.assertRaises(ValidationError):
            User.objects.create_user(email='pessoa@exemplo.com', password=SENHA, name='Outra')

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            email='chefe@exemplo.com', password=SENHA, name='Chefe'
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_administrator)
        self.assertTrue(user.is_editor)
        self.assertTrue(user.is_writer)

    def test_str_shows_name_and_email(self):
        user = User.objects.create_user(email='pessoa@exemplo.com', password=SENHA, name='Pessoa')
        self.assertEqual(str(user), 'Pessoa <pessoa@exemplo.com>')


class GroupCommandTests(TestCase):
    """O comando create_groups (seção 3 do PRD)."""

    def test_creates_the_three_groups(self):
        call_command('create_groups', verbosity=0)
        names = set(Group.objects.values_list('name', flat=True))
        self.assertEqual(names, {GROUP_WRITER, GROUP_EDITOR, GROUP_ADMINISTRATOR})

    def test_is_idempotent(self):
        call_command('create_groups', verbosity=0)
        call_command('create_groups', verbosity=0)
        self.assertEqual(Group.objects.count(), 3)

    def test_administrator_manages_users_and_groups(self):
        call_command('create_groups', verbosity=0)
        group = Group.objects.get(name=GROUP_ADMINISTRATOR)
        codenames = set(group.permissions.values_list('codename', flat=True))
        self.assertIn('add_user', codenames)
        self.assertIn('change_user', codenames)
        self.assertIn('add_group', codenames)

    def test_writer_does_not_manage_users(self):
        call_command('create_groups', verbosity=0)
        group = Group.objects.get(name=GROUP_WRITER)
        codenames = set(group.permissions.values_list('codename', flat=True))
        self.assertNotIn('add_user', codenames)


class ProfileTests(TestCase):
    """Hierarquia dos perfis: o administrador acessa tudo (seção 3)."""

    def setUp(self):
        call_command('create_groups', verbosity=0)

    def _user(self, group_name):
        user = User.objects.create_user(
            email=f'{group_name.lower()}@exemplo.com', password=SENHA, name=group_name
        )
        user.groups.add(Group.objects.get(name=group_name))
        return user

    def test_writer(self):
        user = self._user(GROUP_WRITER)
        self.assertTrue(user.is_writer)
        self.assertFalse(user.is_editor)
        self.assertFalse(user.is_administrator)

    def test_editor(self):
        user = self._user(GROUP_EDITOR)
        self.assertTrue(user.is_writer)
        self.assertTrue(user.is_editor)
        self.assertFalse(user.is_administrator)

    def test_administrator(self):
        user = self._user(GROUP_ADMINISTRATOR)
        self.assertTrue(user.is_writer)
        self.assertTrue(user.is_editor)
        self.assertTrue(user.is_administrator)

    def test_user_without_group(self):
        user = User.objects.create_user(email='sem@exemplo.com', password=SENHA, name='Sem grupo')
        self.assertFalse(user.is_writer)
        self.assertFalse(user.is_editor)
        self.assertFalse(user.is_administrator)


class LoginTests(TestCase):
    """Entrada e saída (RF-012)."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='pessoa@exemplo.com', password=SENHA, name='Pessoa'
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/login.html')

    def test_login_with_email(self):
        response = self.client.post(
            reverse('login'), {'username': self.user.email, 'password': SENHA}
        )
        self.assertRedirects(response, reverse('panel_home'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

    def test_login_with_wrong_password(self):
        response = self.client.post(
            reverse('login'), {'username': self.user.email, 'password': 'errada'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'E-mail ou senha incorretos.')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post(
            reverse('login'), {'username': self.user.email, 'password': SENHA}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)

    def test_logout(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)


@override_settings(LOGIN_ATTEMPT_LIMIT=3, LOGIN_ATTEMPT_WINDOW=900)
class LoginThrottleTests(TestCase):
    """Bloqueio temporário após tentativas seguidas (RNF-007)."""

    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.user = User.objects.create_user(
            email='pessoa@exemplo.com', password=SENHA, name='Pessoa'
        )

    def _try(self, password):
        return self.client.post(
            reverse('login'), {'username': self.user.email, 'password': password}
        )

    def test_blocks_after_the_limit(self):
        for _ in range(3):
            self._try('errada')
        response = self._try(SENHA)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Muitas tentativas seguidas')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_successful_login_clears_the_count(self):
        self._try('errada')
        self._try(SENHA)
        self.client.post(reverse('logout'))
        self._try('errada')
        response = self._try(SENHA)
        self.assertRedirects(response, reverse('panel_home'))


class PasswordResetTests(TestCase):
    """Recuperação de senha (RF-012)."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='pessoa@exemplo.com', password=SENHA, name='Pessoa'
        )

    def test_sends_email_to_a_known_address(self):
        response = self.client.post(reverse('password_reset'), {'email': self.user.email})
        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Mundo dos Animais', mail.outbox[0].subject)
        self.assertIn('/painel/senha/nova/', mail.outbox[0].body)

    def test_unknown_address_does_not_reveal_anything(self):
        response = self.client.post(reverse('password_reset'), {'email': 'ninguem@exemplo.com'})
        self.assertRedirects(response, reverse('password_reset_done'))
        self.assertEqual(len(mail.outbox), 0)

    def test_full_flow_changes_the_password(self):
        self.client.post(reverse('password_reset'), {'email': self.user.email})
        link = [
            line
            for line in mail.outbox[0].body.splitlines()
            if '/painel/senha/nova/' in line
        ][0].strip()
        path = link.split('://')[1]
        path = path[path.index('/'):]

        response = self.client.get(path, follow=True)
        nova = 'outra-senha-longa-9'
        response = self.client.post(
            response.redirect_chain[-1][0] if response.redirect_chain else path,
            {'new_password1': nova, 'new_password2': nova},
        )
        self.assertRedirects(response, reverse('password_reset_complete'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(nova))


class PasswordChangeTests(TestCase):
    """Troca de senha por quem já está autenticado (RF-012)."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='pessoa@exemplo.com', password=SENHA, name='Pessoa'
        )

    def test_requires_login(self):
        response = self.client.get(reverse('password_change'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_changes_the_password(self):
        self.client.force_login(self.user)
        nova = 'outra-senha-longa-9'
        response = self.client.post(
            reverse('password_change'),
            {'old_password': SENHA, 'new_password1': nova, 'new_password2': nova},
        )
        self.assertRedirects(response, reverse('password_change_done'))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(nova))

    def test_short_password_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('password_change'),
            {'old_password': SENHA, 'new_password1': 'curta1', 'new_password2': 'curta1'},
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(SENHA))


class AdminAccessTests(TestCase):
    """Usuários e grupos só para o Administrador (RF-043)."""

    def setUp(self):
        call_command('create_groups', verbosity=0)

    def test_writer_cannot_open_the_django_admin(self):
        user = User.objects.create_user(
            email='redator@exemplo.com', password=SENHA, name='Redator'
        )
        user.groups.add(Group.objects.get(name=GROUP_WRITER))
        self.client.force_login(user)
        response = self.client.get('/django-admin/')
        self.assertEqual(response.status_code, 302)

    def test_administrator_with_staff_opens_the_user_list(self):
        user = User.objects.create_user(
            email='admin@exemplo.com', password=SENHA, name='Admin', is_staff=True
        )
        user.groups.add(Group.objects.get(name=GROUP_ADMINISTRATOR))
        self.client.force_login(user)
        response = self.client.get('/django-admin/authentication/user/')
        self.assertEqual(response.status_code, 200)
