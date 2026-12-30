"""Entrada, saída e recuperação de senha (RF-012).

O bloqueio temporário após tentativas seguidas atende o RNF-007. A contagem fica
no cache, por e-mail e origem, e some sozinha ao fim da janela.

O log registra o que aconteceu, nunca quem: o IP entra apenas como um código curto,
derivado com a chave do site, suficiente para ligar tentativas da mesma origem sem
guardar o endereço (RNF-017, RNF-012).
"""

import hashlib
import logging

from django.conf import settings
from django.contrib.auth import views as auth_views
from django.core.cache import cache
from django.urls import reverse_lazy

from .forms import (
    EmailPasswordResetForm,
    LoginForm,
    PasswordChangeForm,
    SetPasswordForm,
)

logger = logging.getLogger(__name__)


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def _attempt_key(request):
    email = (request.POST.get('username') or '').strip().lower()
    return f'login-attempts:{email}:{_client_ip(request)}'


def _origin_code(request):
    """Código curto da origem, para o log não guardar o IP (RNF-017)."""
    raw = f'{settings.SECRET_KEY}|{_client_ip(request)}'
    return hashlib.sha256(raw.encode()).hexdigest()[:12]


class LoginView(auth_views.LoginView):
    """Entrada no painel, com bloqueio temporário (RF-012, RNF-007)."""

    template_name = 'registration/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def post(self, request, *args, **kwargs):
        if cache.get(_attempt_key(request), 0) >= settings.LOGIN_ATTEMPT_LIMIT:
            minutes = settings.LOGIN_ATTEMPT_WINDOW // 60
            form = self.get_form()
            form.is_valid()
            form.add_error(
                None,
                f'Muitas tentativas seguidas. Tente de novo em até {minutes} minutos '
                'ou recupere a senha.',
            )
            logger.warning(
                'Login bloqueado por tentativas seguidas (origem %s)', _origin_code(request)
            )
            return self.form_invalid(form)
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        cache.delete(_attempt_key(self.request))
        return super().form_valid(form)

    def form_invalid(self, form):
        key = _attempt_key(self.request)
        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, settings.LOGIN_ATTEMPT_WINDOW)
        logger.info('Tentativa de login sem sucesso (origem %s)', _origin_code(self.request))
        return super().form_invalid(form)


class LogoutView(auth_views.LogoutView):
    """Saída por POST, como exige o Django 5."""

    next_page = reverse_lazy('home')


class PasswordChangeView(auth_views.PasswordChangeView):
    form_class = PasswordChangeForm
    success_url = reverse_lazy('password_change_done')


class PasswordChangeDoneView(auth_views.PasswordChangeDoneView):
    pass


class PasswordResetView(auth_views.PasswordResetView):
    """Envia o link de recuperação. No ambiente local, o e-mail vai para o terminal."""

    form_class = EmailPasswordResetForm
    email_template_name = 'registration/password_reset_email.txt'
    subject_template_name = 'registration/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')
    extra_email_context = {'site_name': settings.SITE_NAME}


class PasswordResetDoneView(auth_views.PasswordResetDoneView):
    pass


class PasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    form_class = SetPasswordForm
    success_url = reverse_lazy('password_reset_complete')


class PasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    pass
