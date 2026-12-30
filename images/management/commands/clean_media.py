"""Remove arquivos de mídia que nenhum registro usa (operação, RNF-012).

Imagens apagadas fora do painel, uploads interrompidos e versões de código antigo
deixam arquivos soltos em `media/`. Este comando lista o que sobrou e, quando pedido,
apaga. Ele nunca toca em arquivo que esteja no banco.
"""

from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage

from images.models import MediaImage

MEDIA_FOLDER = 'imagens'


class Command(BaseCommand):
    help = 'Lista (ou apaga, com --apply) arquivos de mídia sem registro no banco.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply',
            action='store_true',
            help='Apaga de verdade. Sem esta opção, o comando apenas lista.',
        )

    def handle(self, *args, **options):
        referenced = set()
        for image in MediaImage.objects.all():
            if image.file:
                referenced.add(image.file.name)
            for variant in (image.variants or {}).values():
                referenced.add(variant['path'])

        try:
            _, files = default_storage.listdir(MEDIA_FOLDER)
        except FileNotFoundError:
            self.stdout.write('Pasta de mídia ainda não existe. Nada a fazer.')
            return

        orphans = [
            f'{MEDIA_FOLDER}/{name}'
            for name in files
            if f'{MEDIA_FOLDER}/{name}' not in referenced
        ]

        if not orphans:
            self.stdout.write(self.style.SUCCESS('Nenhum arquivo solto na pasta de mídia.'))
            return

        total = 0
        for path in orphans:
            try:
                total += default_storage.size(path)
            except (OSError, NotImplementedError):  # pragma: no cover - depende do storage
                pass
            self.stdout.write(f'  {path}')

        resumo = f'{len(orphans)} arquivo(s) sem registro, {total // 1024} KB'

        if not options['apply']:
            self.stdout.write(
                self.style.WARNING(f'{resumo}. Nada foi apagado (use --apply).')
            )
            return

        for path in orphans:
            default_storage.delete(path)
        self.stdout.write(self.style.SUCCESS(f'{resumo}. Apagados.'))
