"""Métricas: visualizações por artigo e dia, e cliques em links de produtos.

RF-031 e RF-041, com as regras de privacidade RN-023, RN-024, RN-026 e RN-027. As
visualizações são somadas por dia, para a tabela não crescer rápido; os cliques são
gravados um a um, porque o relatório precisa do período (RF-032). Nenhum registro
guarda IP, nome ou e-mail.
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


class ProductClick(models.Model):
    """Clique em um link de produto (RF-031).

    Guarda o produto, o artigo de origem e o instante. Nada identifica o leitor
    (RN-026). Clique não é venda nem comissão (RN-020).
    """

    product = models.ForeignKey(
        'products.Product',
        verbose_name='produto',
        on_delete=models.CASCADE,
        related_name='clicks',
    )
    article = models.ForeignKey(
        'articles.Article',
        verbose_name='artigo de origem',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='product_clicks',
    )
    clicked_at = models.DateTimeField('em', default=timezone.now, db_index=True)

    class Meta:
        verbose_name = 'clique em produto'
        verbose_name_plural = 'cliques em produtos'
        ordering = ['-clicked_at']
        indexes = [
            models.Index(fields=['product', 'clicked_at'], name='clique_produto_data'),
            models.Index(fields=['article', 'clicked_at'], name='clique_artigo_data'),
        ]

    def __str__(self):
        return f'{self.product} em {self.clicked_at:%d/%m/%Y %H:%M}'
