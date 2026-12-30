"""Cria ou atualiza os grupos do MVP: Redator, Editor e Administrador (seção 3 do PRD).

O comando é idempotente: pode ser executado de novo a cada etapa, à medida que os
apps de conteúdo entram. As permissões que ainda não existem são listadas como
pendentes, sem interromper a execução.
"""

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction

from authentication.models import GROUP_ADMINISTRATOR, GROUP_EDITOR, GROUP_WRITER

# Permissões por grupo, no formato app_label.codename. Os apps de conteúdo entram
# da E1 em diante; até lá, o que falta aparece como pendente.
WRITER_PERMISSIONS = [
    'articles.add_article',
    'articles.change_article',
    'articles.view_article',
    'articles.preview_article',
    'images.add_mediaimage',
    'images.view_mediaimage',
    'categories.view_category',
    'tags.view_tag',
    'authors.view_author',
    'products.view_product',
]

EDITOR_PERMISSIONS = WRITER_PERMISSIONS + [
    'articles.publish_article',
    'articles.feature_article',
    'images.change_mediaimage',
    'images.delete_mediaimage',
    'categories.add_category',
    'categories.change_category',
    'categories.delete_category',
    'tags.add_tag',
    'tags.change_tag',
    'tags.delete_tag',
    'authors.add_author',
    'authors.change_author',
    'authors.delete_author',
]

# O Administrador acessa tudo: recebe todas as permissões dos apps do projeto,
# inclusive as dos apps que entrarem depois, e as de usuários e grupos (RF-043).
ADMINISTRATOR_APPS = ['authentication', 'auth']

GROUPS = {
    GROUP_WRITER: WRITER_PERMISSIONS,
    GROUP_EDITOR: EDITOR_PERMISSIONS,
    GROUP_ADMINISTRATOR: None,  # resolvido abaixo, por app
}


class Command(BaseCommand):
    help = 'Cria ou atualiza os grupos de acesso e suas permissões.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Mostra o que seria feito, sem gravar nada.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        from django.conf import settings

        self.verbosity = options['verbosity']
        dry_run = options['dry_run']
        local_apps = list(settings.LOCAL_APPS) + ADMINISTRATOR_APPS
        pending = []

        for group_name, codenames in GROUPS.items():
            group, created = Group.objects.get_or_create(name=group_name)

            if codenames is None:
                permissions = list(
                    Permission.objects.filter(content_type__app_label__in=local_apps)
                )
            else:
                permissions, missing = self._resolve(codenames)
                pending.extend(missing)

            if not dry_run:
                group.permissions.set(permissions)

            self._write(
                self.style.SUCCESS(
                    f'{"Criado" if created else "Atualizado"}: {group_name} '
                    f'({len(permissions)} permissões)'
                )
            )

        if pending:
            self._write('')
            self._write(
                self.style.WARNING(
                    'Pendentes, pois os apps ainda não existem (entram da E1 em diante):'
                )
            )
            for codename in sorted(set(pending)):
                self._write(f'  - {codename}')
            self._write('Execute este comando de novo a cada etapa.')

        if dry_run:
            transaction.set_rollback(True)
            self._write(self.style.WARNING('Nada foi gravado (--dry-run).'))

    def _write(self, message):
        """Escreve na saída, respeitando --verbosity."""
        if self.verbosity:
            self.stdout.write(message)

    def _resolve(self, codenames):
        """Separa as permissões existentes das que ainda não foram criadas."""
        found, missing = [], []
        for item in codenames:
            app_label, codename = item.split('.')
            permission = Permission.objects.filter(
                content_type__app_label=app_label, codename=codename
            ).first()
            if permission is None:
                missing.append(item)
            else:
                found.append(permission)
        return found, missing
