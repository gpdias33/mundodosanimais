"""Testes de marketplaces, produtos e cards no artigo.

RF-026 a RF-030 e RN-015 a RN-019, com as histórias US-008 e US-009.
"""

import shutil
import tempfile
from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from analytics.models import ProductClick
from app.testing import create_groups, create_image, create_user
from articles.models import Article, Status
from authors.models import Author
from categories.models import Category
from marketplaces.models import LinkMode, Marketplace

from .models import ArticleProduct, Placement, Product
from .rendering import marked_slugs, render_body, sync_article_products

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-produtos-')


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class ProductTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        cache.clear()
        create_groups()
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')
        self.category = Category.objects.create(name='Cães')
        self.author = Author.objects.create(name='Ana Lima')
        self.image = create_image(self.editor, alt_text='Cão no gramado')
        self.marketplace = Marketplace.objects.create(name='Loja Exemplo')

    def make_product(self, name='Ração premium', **extra):
        fields = {
            'name': name,
            'marketplace': self.marketplace,
            'description': 'Ração seca para filhotes de porte médio.',
            'product_url': 'https://loja.exemplo/racao',
            'affiliate_url': 'https://loja.exemplo/racao?tag=mundodosanimais',
        }
        fields.update(extra)
        return Product.objects.create(**fields)

    def make_article(self, body='<p>Texto.</p>', **extra):
        fields = {
            'title': 'Como escolher a ração',
            'summary': 'Guia curto.',
            'body': body,
            'category': self.category,
            'author': self.author,
            'cover': self.image,
            'created_by': self.editor,
            'status': Status.PUBLISHED,
            'publish_at': timezone.now() - timedelta(hours=1),
        }
        fields.update(extra)
        return Article.objects.create(**fields)


class MarketplaceTests(ProductTestCase):
    """Cadastro de marketplaces (RF-026)."""

    def test_slug_and_defaults(self):
        marketplace = Marketplace.objects.create(name='Mercado Grande')
        self.assertEqual(marketplace.slug, 'mercado-grande')
        self.assertEqual(marketplace.link_mode, LinkMode.DIRECT)
        self.assertFalse(marketplace.allows_price)

    def test_administrator_creates(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('marketplace_create'),
            {
                'name': 'Outra Loja',
                'slug': '',
                'link_mode': LinkMode.REDIRECT,
                'allows_price': 'on',
                'disclosure_text': '',
                'is_active': 'on',
            },
        )
        self.assertRedirects(response, reverse('marketplace_list'))
        marketplace = Marketplace.objects.get(slug='outra-loja')
        self.assertTrue(marketplace.uses_redirect)
        self.assertTrue(marketplace.allows_price)

    def test_marketplaces_are_for_the_administrator_only(self):
        """Cadastrar produtos e marketplaces é do Administrador (seção 3 do PRD)."""
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('marketplace_list')).status_code, 403)
        self.assertEqual(self.client.get(reverse('marketplace_create')).status_code, 403)

        self.client.force_login(self.administrator)
        self.assertEqual(self.client.get(reverse('marketplace_list')).status_code, 200)

    def test_marketplace_with_products_is_protected(self):
        self.make_product()
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('marketplace_delete', args=[self.marketplace.pk]), follow=True
        )
        self.assertTrue(Marketplace.objects.filter(pk=self.marketplace.pk).exists())
        self.assertContains(response, 'Desative-o em vez de excluí-lo')


class ProductModelTests(ProductTestCase):
    """Cadastro de produtos (RF-027, RF-028, US-008)."""

    def test_slug_from_name(self):
        self.assertEqual(self.make_product().slug, 'racao-premium')

    def test_only_https_urls(self):
        product = Product(
            name='Coleira',
            marketplace=self.marketplace,
            product_url='http://loja.exemplo/coleira',
            affiliate_url='https://loja.exemplo/coleira?tag=x',
        )
        with self.assertRaises(ValidationError) as error:
            product.full_clean()
        self.assertIn('product_url', error.exception.message_dict)

    def test_price_requires_currency_and_date(self):
        product = self.make_product(price=Decimal('99.90'), currency='', price_checked_at=None)
        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_price_only_when_the_marketplace_allows(self):
        """O preço só aparece com permissão e verificação recente (RN-019)."""
        product = self.make_product(
            price=Decimal('99.90'), currency='BRL', price_checked_at=timezone.now()
        )
        self.assertFalse(product.shows_price)

        self.marketplace.allows_price = True
        self.marketplace.save()
        product.refresh_from_db()
        self.assertTrue(product.shows_price)

    def test_old_price_check_hides_the_price(self):
        self.marketplace.allows_price = True
        self.marketplace.save()
        product = self.make_product(
            price=Decimal('99.90'),
            currency='BRL',
            price_checked_at=timezone.now() - timedelta(days=8),
        )
        self.assertFalse(product.price_is_fresh)
        self.assertFalse(product.shows_price)

    def test_inactive_product_is_not_visible(self):
        product = self.make_product(is_active=False)
        self.assertFalse(product.is_visible)

    def test_inactive_marketplace_hides_the_product(self):
        product = self.make_product()
        self.marketplace.is_active = False
        self.marketplace.save()
        product.refresh_from_db()
        self.assertFalse(product.is_visible)

    def test_link_follows_the_marketplace_mode(self):
        product = self.make_product()
        article = self.make_article()
        self.assertEqual(product.link_for(article), product.affiliate_url)

        self.marketplace.link_mode = LinkMode.REDIRECT
        self.marketplace.save()
        product.refresh_from_db()
        self.assertEqual(
            product.link_for(article),
            f'{reverse("product_go", args=[product.slug])}?artigo={article.pk}',
        )


class ArticleProductSyncTests(ProductTestCase):
    """Marcação no texto e sincronização (RF-029)."""

    def test_marked_slugs_in_order_without_repeating(self):
        body = '<p>[[produto:a]]</p><p>texto</p><p>[[produto:b]]</p><p>[[produto:a]]</p>'
        self.assertEqual(marked_slugs(body), ['a', 'b'])

    def test_sync_creates_rows_from_the_text(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        sync_article_products(article)

        row = ArticleProduct.objects.get(article=article, product=product)
        self.assertEqual(row.placement, Placement.IN_TEXT)

    def test_removing_the_marker_removes_the_row(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        sync_article_products(article)

        article.body = '<p>Sem produto.</p>'
        article.save()
        sync_article_products(article)
        self.assertEqual(ArticleProduct.objects.count(), 0)

    def test_end_block_products(self):
        product = self.make_product()
        article = self.make_article()
        sync_article_products(article, end_products=[product])

        row = ArticleProduct.objects.get(article=article, product=product)
        self.assertEqual(row.placement, Placement.AT_END)

    def test_product_in_the_text_is_not_repeated_at_the_end(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        sync_article_products(article, end_products=[product])

        rows = ArticleProduct.objects.filter(article=article)
        self.assertEqual(rows.count(), 1)
        self.assertEqual(rows.first().placement, Placement.IN_TEXT)

    def test_unknown_reference_is_ignored(self):
        article = self.make_article(body='<p>[[produto:nao-existe]]</p>')
        sync_article_products(article)
        self.assertEqual(ArticleProduct.objects.count(), 0)


class ProductCardTests(ProductTestCase):
    """Card no artigo e avisos (RF-029, RF-030, RN-016, RN-017)."""

    def test_card_replaces_the_marker(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')

        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, product.name)
        self.assertContains(response, 'Produto recomendado')
        self.assertNotContains(response, '[[produto:')

    def test_commercial_notice_before_the_first_product(self):
        """O leitor vê o aviso comercial antes do primeiro produto (US-008)."""
        first = self.make_product(name='Primeiro')
        second = self.make_product(name='Segundo')
        article = self.make_article(
            body=f'<p>[[produto:{first.slug}]]</p><p>[[produto:{second.slug}]]</p>'
        )

        html = self.client.get(article.get_absolute_url()).content.decode()
        self.assertEqual(html.count('commercial-notice'), 1)
        self.assertLess(html.index('commercial-notice'), html.index('Primeiro'))

    def test_each_card_has_its_own_disclosure(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        html = self.client.get(article.get_absolute_url()).content.decode()
        self.assertIn('product-card__disclosure', html)
        self.assertIn('Vendido por Loja Exemplo', html)

    def test_marketplace_disclosure_wins(self):
        self.marketplace.disclosure_text = 'Aviso exigido pela Loja Exemplo.'
        self.marketplace.save()
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')

        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'Aviso exigido pela Loja Exemplo.')

    def test_link_rel_marks_the_commercial_link(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        self.assertContains(
            self.client.get(article.get_absolute_url()),
            'rel="sponsored nofollow noopener"',
        )

    def test_inactive_product_disappears_without_breaking_the_text(self):
        """Desativar o produto remove o card de todos os artigos (US-008, RN-016)."""
        product = self.make_product()
        article = self.make_article(
            body=f'<p>Antes.</p><p>[[produto:{product.slug}]]</p><p>Depois.</p>'
        )

        product.is_active = False
        product.save()

        html = self.client.get(article.get_absolute_url()).content.decode()
        self.assertNotIn(product.name, html)
        self.assertNotIn('[[produto:', html)
        self.assertIn('Antes.', html)
        self.assertIn('Depois.', html)

    def test_changing_the_affiliate_link_updates_every_article(self):
        """Trocar o link no cadastro atualiza todos os artigos (US-008, RN-015)."""
        product = self.make_product()
        first = self.make_article(
            title='Primeiro artigo', body=f'<p>[[produto:{product.slug}]]</p>'
        )
        second = self.make_article(
            title='Segundo artigo', body=f'<p>[[produto:{product.slug}]]</p>'
        )

        product.affiliate_url = 'https://loja.exemplo/racao?tag=novo'
        product.save()

        for article in (first, second):
            with self.subTest(article=article):
                self.assertContains(
                    self.client.get(article.get_absolute_url()),
                    'https://loja.exemplo/racao?tag=novo',
                )

    def test_price_appears_only_when_allowed(self):
        self.marketplace.allows_price = True
        self.marketplace.save()
        product = self.make_product(
            price=Decimal('129.90'), currency='BRL', price_checked_at=timezone.now()
        )
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')

        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, '129,90')
        self.assertContains(response, 'pode ter mudado')

    def test_end_block_is_rendered(self):
        product = self.make_product()
        article = self.make_article()
        sync_article_products(article, end_products=[product])

        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'Produtos citados')
        self.assertContains(response, product.name)

    def test_render_body_without_markers_is_untouched(self):
        article = self.make_article(body='<p>Só texto.</p>')
        self.assertEqual(render_body(article), '<p>Só texto.</p>')


class ClickTests(ProductTestCase):
    """Registro de cliques (RF-031, RN-018, RN-024, US-009)."""

    def setUp(self):
        super().setUp()
        self.product = self.make_product()
        self.article = self.make_article(body=f'<p>[[produto:{self.product.slug}]]</p>')
        self.navigator = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)'

    def post_click(self, **extra):
        return self.client.post(
            reverse('product_click'),
            {'produto': self.product.slug, 'artigo': self.article.pk},
            HTTP_USER_AGENT=self.navigator,
            **extra,
        )

    def test_direct_link_records_by_beacon(self):
        response = self.post_click()
        self.assertEqual(response.status_code, 204)

        click = ProductClick.objects.get()
        self.assertEqual(click.product, self.product)
        self.assertEqual(click.article, self.article)

    def test_repeat_within_ten_seconds_counts_once(self):
        for _ in range(3):
            self.post_click()
        self.assertEqual(ProductClick.objects.count(), 1)

    def test_no_personal_data_is_stored(self):
        """O registro não contém IP, nome ou e-mail (US-009)."""
        self.post_click(REMOTE_ADDR='203.0.113.7')
        click = ProductClick.objects.get()
        fields = {field.name for field in click._meta.get_fields()}
        self.assertEqual(fields & {'ip', 'ip_address', 'user', 'email'}, set())
        self.assertNotIn('203.0.113.7', str(click.__dict__))

    def test_bots_do_not_count(self):
        self.client.post(
            reverse('product_click'),
            {'produto': self.product.slug, 'artigo': self.article.pk},
            HTTP_USER_AGENT='Mozilla/5.0 (compatible; Googlebot/2.1)',
        )
        self.assertEqual(ProductClick.objects.count(), 0)

    def test_internal_users_do_not_count(self):
        self.client.force_login(self.editor)
        self.post_click()
        self.assertEqual(ProductClick.objects.count(), 0)

    def test_unknown_product_is_ignored(self):
        response = self.client.post(
            reverse('product_click'), {'produto': 'nao-existe'},
            HTTP_USER_AGENT=self.navigator,
        )
        self.assertEqual(response.status_code, 204)
        self.assertEqual(ProductClick.objects.count(), 0)

    def test_redirect_mode_sends_the_reader_to_the_marketplace(self):
        self.marketplace.link_mode = LinkMode.REDIRECT
        self.marketplace.save()

        response = self.client.get(
            reverse('product_go', args=[self.product.slug]),
            {'artigo': self.article.pk},
            HTTP_USER_AGENT=self.navigator,
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self.product.affiliate_url)
        self.assertEqual(ProductClick.objects.count(), 1)

    def test_redirect_of_inactive_product_goes_to_the_product_page(self):
        self.marketplace.link_mode = LinkMode.REDIRECT
        self.marketplace.save()
        self.product.is_active = False
        self.product.save()

        response = self.client.get(
            reverse('product_go', args=[self.product.slug]), HTTP_USER_AGENT=self.navigator
        )
        self.assertEqual(response.url, self.product.product_url)
        self.assertEqual(ProductClick.objects.count(), 0)

    def test_the_reader_gets_through_even_if_recording_fails(self):
        """O link leva ao marketplace mesmo que o registro falhe (US-009)."""
        from unittest.mock import patch

        self.marketplace.link_mode = LinkMode.REDIRECT
        self.marketplace.save()

        with patch(
            'analytics.services.ProductClick.objects.create', side_effect=OSError('banco fora')
        ):
            response = self.client.get(
                reverse('product_go', args=[self.product.slug]),
                HTTP_USER_AGENT=self.navigator,
            )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, self.product.affiliate_url)


class ProductPanelTests(ProductTestCase):
    """Telas de produto no painel (RF-027)."""

    def test_administrator_creates_a_product(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('product_create'),
            {
                'name': 'Coleira antipulgas',
                'slug': '',
                'marketplace': self.marketplace.pk,
                'description': 'Protege por 8 meses.',
                'product_url': 'https://loja.exemplo/coleira',
                'affiliate_url': 'https://loja.exemplo/coleira?tag=x',
                'button_label': 'Ver na loja',
                'currency': 'BRL',
                'notes': '',
                'is_active': 'on',
            },
        )
        product = Product.objects.get(slug='coleira-antipulgas')
        self.assertRedirects(response, reverse('product_detail', args=[product.pk]))

    def test_editor_cannot_create(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('product_create')).status_code, 403)

    def test_editor_sees_the_reference_to_use_in_the_article(self):
        product = self.make_product()
        self.client.force_login(self.editor)
        response = self.client.get(reverse('product_list'))
        self.assertContains(response, f'[[produto:{product.slug}]]')

    def test_product_used_in_an_article_is_protected(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        sync_article_products(article)

        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('product_delete', args=[product.pk]), follow=True
        )
        self.assertTrue(Product.objects.filter(pk=product.pk).exists())
        self.assertContains(response, 'Desative o produto')

    def test_detail_shows_where_the_product_appears(self):
        product = self.make_product()
        article = self.make_article(body=f'<p>[[produto:{product.slug}]]</p>')
        sync_article_products(article)

        self.client.force_login(self.administrator)
        response = self.client.get(reverse('product_detail', args=[product.pk]))
        self.assertContains(response, article.title)
