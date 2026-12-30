"""Testes do relatório de cliques, do expurgo e da tela inicial do painel.

RF-032, RF-040 e RN-020, RN-027, com as histórias US-009 e US-011.
"""

import shutil
import tempfile
from datetime import timedelta

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.testing import create_groups, create_image, create_user
from articles.models import Article, Status
from authors.models import Author
from categories.models import Category
from contacts.models import ContactMessage
from marketplaces.models import Marketplace
from products.models import Product

from .models import ArticleViewDaily, ProductClick

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-metricas-')


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class MetricsTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        cache.clear()
        create_groups()
        self.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')

        self.category = Category.objects.create(name='Cães')
        self.author = Author.objects.create(name='Ana Lima')
        self.image = create_image(self.editor, alt_text='Cão no gramado')
        self.marketplace = Marketplace.objects.create(name='Loja Exemplo')
        self.product = Product.objects.create(
            name='Ração premium',
            marketplace=self.marketplace,
            product_url='https://loja.exemplo/racao',
            affiliate_url='https://loja.exemplo/racao?tag=x',
        )

    def make_article(self, title='Como escolher a ração', **extra):
        fields = {
            'title': title,
            'summary': 'Guia curto.',
            'body': '<p>Texto.</p>',
            'category': self.category,
            'author': self.author,
            'cover': self.image,
            'created_by': self.editor,
            'status': Status.PUBLISHED,
            'publish_at': timezone.now() - timedelta(hours=1),
        }
        fields.update(extra)
        return Article.objects.create(**fields)


class ClickReportTests(MetricsTestCase):
    """Relatório por produto, artigo e período (RF-032, US-009)."""

    def setUp(self):
        super().setUp()
        self.article = self.make_article()
        self.other = self.make_article(title='Outro artigo')
        for _ in range(3):
            ProductClick.objects.create(product=self.product, article=self.article)
        ProductClick.objects.create(product=self.product, article=self.other)
        self.client.force_login(self.administrator)

    def test_report_groups_by_product_and_article(self):
        response = self.client.get(reverse('click_report'))
        self.assertEqual(response.status_code, 200)
        rows = list(response.context['rows'])
        self.assertEqual(rows[0]['total'], 3)
        self.assertEqual(response.context['total_clicks'], 4)

    def test_filter_by_article(self):
        response = self.client.get(reverse('click_report'), {'artigo': self.other.pk})
        self.assertEqual(response.context['total_clicks'], 1)

    def test_filter_by_product(self):
        other_product = Product.objects.create(
            name='Coleira',
            marketplace=self.marketplace,
            product_url='https://loja.exemplo/coleira',
            affiliate_url='https://loja.exemplo/coleira?tag=x',
        )
        ProductClick.objects.create(product=other_product, article=self.article)

        response = self.client.get(reverse('click_report'), {'produto': other_product.pk})
        self.assertEqual(response.context['total_clicks'], 1)

    def test_filter_by_period(self):
        old = ProductClick.objects.create(product=self.product, article=self.article)
        ProductClick.objects.filter(pk=old.pk).update(
            clicked_at=timezone.now() - timedelta(days=90)
        )

        response = self.client.get(reverse('click_report'))
        self.assertEqual(response.context['total_clicks'], 4)

        start = (timezone.localdate() - timedelta(days=120)).isoformat()
        response = self.client.get(reverse('click_report'), {'de': start})
        self.assertEqual(response.context['total_clicks'], 5)

    def test_csv_export(self):
        response = self.client.get(reverse('click_report'), {'formato': 'csv'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn('attachment; filename="cliques-', response['Content-Disposition'])

        body = response.content.decode('utf-8-sig')
        self.assertIn('Produto;Artigo;Cliques;Período', body)
        self.assertIn('Ração premium', body)
        self.assertIn('Clique não é venda nem comissão', body)

    def test_the_screen_says_a_click_is_not_a_sale(self):
        """Os relatórios exibem a ressalva (RN-020)."""
        response = self.client.get(reverse('click_report'))
        self.assertContains(response, 'Clique não é venda nem comissão')

    def test_editor_has_no_access(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('click_report')).status_code, 403)

    def test_invalid_period_does_not_break(self):
        response = self.client.get(reverse('click_report'), {'de': 'ontem'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_clicks'], 0)


class PanelHomeTests(MetricsTestCase):
    """Tela inicial do painel com dados reais (RF-040, US-011)."""

    def test_counts_by_status(self):
        self.make_article(title='Publicado')
        Article.objects.create(title='Rascunho', created_by=self.editor)
        Article.objects.create(
            title='Em revisão', created_by=self.editor, status=Status.IN_REVIEW
        )

        self.client.force_login(self.editor)
        response = self.client.get(reverse('panel_home'))
        labels = {item['label']: item['value'] for item in response.context['indicators']}
        self.assertEqual(labels['Rascunhos'], 1)
        self.assertEqual(labels['Em revisão'], 1)
        self.assertEqual(labels['Publicados'], 1)

    def test_writer_sees_only_own_numbers(self):
        Article.objects.create(title='Do editor', created_by=self.editor)
        Article.objects.create(title='Do redator', created_by=self.writer)

        self.client.force_login(self.writer)
        response = self.client.get(reverse('panel_home'))
        labels = {item['label']: item['value'] for item in response.context['indicators']}
        self.assertEqual(labels['Rascunhos'], 1)

    def test_next_scheduled_articles(self):
        article = self.make_article(
            title='Agendado',
            status=Status.SCHEDULED,
            publish_at=timezone.now() + timedelta(days=1),
        )
        self.client.force_login(self.editor)
        response = self.client.get(reverse('panel_home'))
        self.assertIn(article, response.context['scheduled'])
        self.assertContains(response, 'Agendado')

    def test_most_read_uses_real_numbers(self):
        article = self.make_article()
        ArticleViewDaily.objects.create(
            article=article, date=timezone.localdate(), count=42
        )

        self.client.force_login(self.editor)
        response = self.client.get(reverse('panel_home'))
        self.assertContains(response, '42 visualizações')

    def test_clicks_only_for_the_administrator(self):
        article = self.make_article()
        ProductClick.objects.create(product=self.product, article=article)

        self.client.force_login(self.editor)
        response = self.client.get(reverse('panel_home'))
        self.assertNotContains(response, 'Produtos com mais cliques')

        self.client.force_login(self.administrator)
        response = self.client.get(reverse('panel_home'))
        self.assertContains(response, 'Produtos com mais cliques')
        self.assertContains(response, 'Ração premium')

    def test_empty_screen_guides_the_next_step(self):
        """Sem dados, a tela orienta o próximo passo (US-011)."""
        self.client.force_login(self.editor)
        response = self.client.get(reverse('panel_home'))
        self.assertContains(response, 'Nada agendado')
        self.assertContains(response, 'Sem visualizações ainda')

    def test_menu_shows_only_what_the_profile_can_open(self):
        self.client.force_login(self.writer)
        response = self.client.get(reverse('panel_home'))
        self.assertNotContains(response, reverse('click_report'))
        self.assertNotContains(response, reverse('marketplace_list'))
        self.assertContains(response, reverse('product_list'))

        self.client.force_login(self.administrator)
        response = self.client.get(reverse('panel_home'))
        self.assertContains(response, reverse('click_report'))

    def test_deactivated_user_loses_access_and_keeps_articles(self):
        """Desativar um usuário encerra o acesso e mantém os artigos (US-011)."""
        article = self.make_article(created_by=self.writer)
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('panel_home')).status_code, 200)

        self.writer.is_active = False
        self.writer.save()

        response = self.client.get(reverse('panel_home'))
        self.assertEqual(response.status_code, 302)
        article.refresh_from_db()
        self.assertEqual(article.created_by, self.writer)


class PurgeCommandTests(MetricsTestCase):
    """Expurgo dos dados com prazo (RN-027)."""

    def setUp(self):
        super().setUp()
        self.article = self.make_article()

        recent = ProductClick.objects.create(product=self.product, article=self.article)
        old = ProductClick.objects.create(product=self.product, article=self.article)
        ProductClick.objects.filter(pk=old.pk).update(
            clicked_at=timezone.now() - timedelta(days=400)
        )
        self.recent_click = recent

        ContactMessage.objects.create(name='Nova', email='a@exemplo.com', message='Oi')
        old_message = ContactMessage.objects.create(
            name='Antiga', email='b@exemplo.com', message='Oi'
        )
        ContactMessage.objects.filter(pk=old_message.pk).update(
            created_at=timezone.now() - timedelta(days=400)
        )

    def test_purges_only_what_is_past_the_deadline(self):
        call_command('purge_data', verbosity=0)
        self.assertEqual(list(ProductClick.objects.all()), [self.recent_click])
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.get().name, 'Nova')

    def test_dry_run_changes_nothing(self):
        call_command('purge_data', '--dry-run', verbosity=0)
        self.assertEqual(ProductClick.objects.count(), 2)
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_daily_totals_are_kept(self):
        ArticleViewDaily.objects.create(
            article=self.article,
            date=timezone.localdate() - timedelta(days=800),
            count=5,
        )
        call_command('purge_data', verbosity=0)
        self.assertEqual(ArticleViewDaily.objects.count(), 1)
