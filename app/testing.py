"""Apoio aos testes: contas, perfis e imagens de exemplo.

Não é um arquivo de testes: é usado pelos `tests.py` de cada app.
"""

from io import BytesIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.mail.backends.base import BaseEmailBackend
from django.core.management import call_command
from PIL import Image

PASSWORD = 'senha-bem-longa-1'


class BrokenEmailBackend(BaseEmailBackend):
    """Backend que sempre falha, para conferir que a falha de aviso é tolerada."""

    def send_messages(self, email_messages):
        raise OSError('Servidor de e-mail indisponível (simulado nos testes).')


def create_groups():
    call_command('create_groups', verbosity=0)


def create_user(email, name='Pessoa', group=None, **extra):
    """Cria uma conta e, se indicado, coloca no grupo do perfil."""
    user = get_user_model().objects.create_user(
        email=email, password=PASSWORD, name=name, **extra
    )
    if group:
        user.groups.add(Group.objects.get(name=group))
        # As permissões ficam em cache por instância depois do primeiro acesso.
        user = get_user_model().objects.get(pk=user.pk)
    return user


def image_bytes(width=1200, height=800, image_format='JPEG', color=(120, 180, 90)):
    """Devolve os bytes de uma imagem de exemplo."""
    buffer = BytesIO()
    Image.new('RGB', (width, height), color).save(buffer, format=image_format)
    return buffer.getvalue()


def uploaded_image(name='foto.jpg', width=1200, height=800, image_format='JPEG'):
    """Imagem pronta para ser enviada por um formulário."""
    content_types = {'JPEG': 'image/jpeg', 'PNG': 'image/png', 'WEBP': 'image/webp'}
    return SimpleUploadedFile(
        name,
        image_bytes(width, height, image_format),
        content_type=content_types[image_format],
    )


def create_image(uploaded_by, alt_text='Cão no gramado', **extra):
    """Cria uma imagem da biblioteca, já processada."""
    from images.models import MediaImage

    return MediaImage.objects.create(
        file=uploaded_image(**extra),
        alt_text=alt_text,
        uploaded_by=uploaded_by,
    )
