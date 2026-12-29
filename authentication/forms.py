"""Formulários de acesso e de cadastro de usuário no Django Admin."""

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm as BasePasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm as BaseSetPasswordForm,
    UserChangeForm as BaseUserChangeForm,
    UserCreationForm as BaseUserCreationForm,
)

from .models import User

BOOTSTRAP_INPUT = 'form-control'


def _style(fields):
    """Aplica as classes do Bootstrap aos campos do formulário."""
    for field in fields.values():
        css = field.widget.attrs.get('class', '')
        field.widget.attrs['class'] = f'{css} {BOOTSTRAP_INPUT}'.strip()


class LoginForm(AuthenticationForm):
    """Entrada pelo e-mail (RF-012)."""

    username = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={'autofocus': True, 'autocomplete': 'email'}),
    )

    error_messages = {
        **AuthenticationForm.error_messages,
        'invalid_login': 'E-mail ou senha incorretos.',
        'inactive': 'Esta conta está desativada.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class EmailPasswordResetForm(PasswordResetForm):
    """Recuperação de senha pelo e-mail (RF-012)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class PasswordChangeForm(BasePasswordChangeForm):
    """Troca de senha por quem já está autenticado (RF-012)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class SetPasswordForm(BaseSetPasswordForm):
    """Nova senha a partir do link enviado por e-mail (RF-012)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class UserCreationForm(BaseUserCreationForm):
    """Cadastro de conta interna pelo Django Admin (RF-043)."""

    class Meta(BaseUserCreationForm.Meta):
        model = User
        fields = ('email', 'name')


class UserChangeForm(BaseUserChangeForm):
    class Meta(BaseUserChangeForm.Meta):
        model = User
        fields = '__all__'
