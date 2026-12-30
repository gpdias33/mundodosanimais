"""Expurgo dos dados com prazo de retenção (RN-027, RNF-012).

Cliques ficam 13 meses e mensagens de contato, 12. Totais diários não têm prazo,
porque não identificam ninguém. Na E6 o `cron` passa a executar este comando.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

CLICK_RETENTION_DAYS = 395  # 13 meses
CONTACT_RETENTION_DAYS = 365  # 12 meses


class Command(BaseCommand):
    help = 'Apaga cliques e mensagens de contato fora do prazo de retenção (RN-027).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Mostra quanto seria apagado, sem apagar.',
        )

    def handle(self, *args, **options):
        from analytics.models import ProductClick
        from contacts.models import ContactMessage

        now = timezone.now()
        clicks = ProductClick.objects.filter(
            clicked_at__lt=now - timedelta(days=CLICK_RETENTION_DAYS)
        )
        messages = ContactMessage.objects.filter(
            created_at__lt=now - timedelta(days=CONTACT_RETENTION_DAYS)
        )

        totals = (clicks.count(), messages.count())

        if options['dry_run']:
            self.stdout.write(
                self.style.WARNING(
                    f'Seriam apagados: {totals[0]} cliques e {totals[1]} mensagens. '
                    'Nada foi gravado (--dry-run).'
                )
            )
            return

        clicks.delete()
        messages.delete()
        self.stdout.write(
            self.style.SUCCESS(
                f'Apagados: {totals[0]} cliques e {totals[1]} mensagens de contato.'
            )
        )
