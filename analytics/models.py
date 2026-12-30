"""Visualizações por artigo e por dia (RF-041, RN-023, RN-026).

Os totais são somados por dia, em vez de uma linha por visita, para a tabela não
crescer rápido. Nenhum evento guarda IP, nome ou e-mail.
"""

from django.db import models
from django.db.models import F
from django.utils import timezone


class ArticleViewDaily(models.Model):
    """Total de visualizações de um artigo em um dia."""

    article = models.ForeignKey(
        'articles.Article',
        verbose_name='artigo',
        on_delete=models.CASCADE,
        related_name='daily_views',
    )
    date = models.DateField('dia')
    count = models.PositiveIntegerField('visualizações', default=0)

    class Meta:
        verbose_name = 'visualização diária'
        verbose_name_plural = 'visualizações diárias'
        ordering = ['-date']
        constraints = [
            models.UniqueConstraint(fields=['article', 'date'], name='visualizacao_artigo_dia'),
        ]
        indexes = [
            models.Index(fields=['article', 'date'], name='visualizacao_artigo_data'),
        ]

    def __str__(self):
        return f'{self.article}: {self.count} em {self.date:%d/%m/%Y}'

    @classmethod
    def add_view(cls, article, when=None):
        """Soma uma visualização ao dia, em uma única consulta quando a linha existe."""
        day = (when or timezone.localtime()).date()
        updated = cls.objects.filter(article=article, date=day).update(count=F('count') + 1)
        if not updated:
            cls.objects.create(article=article, date=day, count=1)
