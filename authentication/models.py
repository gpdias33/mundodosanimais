"""Usuário próprio do sistema, com e-mail no lugar do nome de usuário.

O modelo existe desde a primeira migração, porque trocá-lo depois é trabalhoso
(seção 10 do PRD). Os perfis do MVP são grupos: Redator, Editor e Administrador
(seção 3), criados pelo comando `create_groups`.
"""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

GROUP_WRITER = 'Redator'
GROUP_EDITOR = 'Editor'
GROUP_ADMINISTRATOR = 'Administrador'


class UserManager(BaseUserManager):
    """Cria contas a partir do e-mail, sem nome de usuário."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('O e-mail é obrigatório.')
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.full_clean(exclude=['password'])
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('O superusuário precisa de is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('O superusuário precisa de is_superuser=True.')
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Conta interna: redator, editor ou administrador."""

    email = models.EmailField('e-mail', unique=True)
    name = models.CharField('nome', max_length=150)
    is_active = models.BooleanField(
        'ativo',
        default=True,
        help_text='Desmarque para encerrar o acesso sem apagar a conta (US-011).',
    )
    is_staff = models.BooleanField(
        'acessa o Django Admin',
        default=False,
        help_text='Necessário, junto com o grupo Administrador, para gerir usuários (RF-043).',
    )
    date_joined = models.DateTimeField('entrou em', default=timezone.now)
    created_at = models.DateTimeField('criado em', auto_now_add=True)
    updated_at = models.DateTimeField('atualizado em', auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        verbose_name = 'usuário'
        verbose_name_plural = 'usuários'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} <{self.email}>'

    def clean(self):
        super().clean()
        self.email = self.__class__.objects.normalize_email(self.email).lower()

    def get_full_name(self):
        return self.name

    def get_short_name(self):
        return self.name.split(' ')[0] if self.name else self.email

    def in_group(self, name):
        """Diz se a conta está no grupo. O superusuário conta como todos."""
        if self.is_superuser:
            return True
        return self.groups.filter(name=name).exists()

    @property
    def is_administrator(self):
        return self.in_group(GROUP_ADMINISTRATOR)

    @property
    def is_editor(self):
        """Editor ou administrador: o administrador acessa tudo (seção 3)."""
        return self.is_administrator or self.in_group(GROUP_EDITOR)

    @property
    def is_writer(self):
        """Qualquer perfil interno escreve artigos (seção 3)."""
        return self.is_editor or self.in_group(GROUP_WRITER)
