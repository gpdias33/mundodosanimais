"""Testes da homologação: segurança, consultas, privacidade e operação.

Fecham os RNF que a E5 verifica no computador: RNF-003 (consultas constantes),
RNF-007 e RNF-008 (acesso e proteção web), RNF-012 (LGPD), RNF-017 (logs).
"""

import shutil
import tempfile
from datetime import timedelta

from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from analytics.models import ProductClick
from app.testing import create_groups, create_image, create_user
from articles.models import Article, Status
from authors.models import Author
from categories.models import Category
from contacts.models import ContactMessage
from images.models import MediaImage
from marketplaces.models import Marketplace
from pages.models import Page, SiteSetting
from products.models import Product
from tags.models import Tag

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-homolog-')


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class HomologTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        cache.clear()
        create_groups()
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.category = Category.objects.create(name='Cães')
        self.author = Author.objects.create(name='Ana Lima')
        self.image = create_image(self.editor, alt_text='Cão no gramado')
        self.tag = Tag.objects.create(name='Filhotes')

    def make_public(self, title='Como escolher a ração', **extra):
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
        article = Article.objects.create(**fields)
        article.tags.add(self.tag)
        return article


class SecurityHeaderTests(HomologTestCase):
    """Cabeçalhos de proteção web (RNF-008)."""

    def test_csp_is_restrictive(self):
        response = self.client.get(reverse('home'))
        policy = response.headers['Content-Security-Policy']

        self.assertIn("default-src 'self'", policy)
        self.assertIn("object-src 'none'", policy)
        self.assertIn("frame-ancestors 'none'", policy)
        self.assertIn("base-uri 'self'", policy)
        self.assertIn("form-action 'self'", policy)
        self.assertNotIn("'unsafe-inline'", policy)
        self.assertNotIn("'unsafe-eval'", policy)

    def test_csp_allows_only_the_declared_embeds(self):
        policy = self.client.get(reverse('home')).headers['Content-Security-Policy']
        self.assertIn('frame-src https://www.youtube.com', policy)
        self.assertNotIn('frame-src *', policy)

    def test_every_response_has_a_fresh_nonce(self):
        first = self.client.get(reverse('home'))
        second = self.client.get(reverse('home'))

        def nonce(response):
            policy = response.headers['Content-Security-Policy']
            return policy.split("'nonce-")[1].split("'")[0]

        self.assertNotEqual(nonce(first), nonce(second))
        self.assertIn(nonce(first), first.content.decode())

    def test_other_protection_headers(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.headers['X-Frame-Options'], 'DENY')
        self.assertEqual(response.headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(response.headers['Referrer-Policy'], 'same-origin')
        self.assertIn('geolocation=()', response.headers['Permissions-Policy'])

    def test_no_inline_style_attribute_in_the_pages(self):
        """A CSP recusa `style=`: as larguras viram classe (RNF-008)."""
        article = self.make_public()
        self.client.force_login(self.editor)
        for url in (reverse('home'), article.get_absolute_url(), reverse('article_list')):
            with self.subTest(url=url):
                self.assertNotIn('style="', self.client.get(url).content.decode())

    @override_settings(CSP_REPORT_ONLY=True)
    def test_report_only_mode(self):
        response = self.client.get(reverse('home'))
        self.assertIn('Content-Security-Policy-Report-Only', response.headers)
        self.assertNotIn('Content-Security-Policy', response.headers)


class QueryBudgetTests(HomologTestCase):
    """O número de consultas por listagem não cresce com os itens (RNF-003)."""

    def assert_constant_queries(self, url, create_more):
        SiteSetting.load()
        # Primeira visita: cria o registro do dia na contagem de visualizações, que
        # de outro modo apareceria como uma consulta a mais só na primeira medição.
        self.client.get(url)
        cache.clear()
        with CaptureQueriesContext(connection) as poucos:
            self.client.get(url)

        create_more()
        cache.clear()
        with CaptureQueriesContext(connection) as muitos:
            self.client.get(url)

        self.assertEqual(
            len(muitos), len(poucos), f'{url} consulta por item: {len(poucos)} → {len(muitos)}'
        )

    def test_home(self):
        self.make_public(title='Primeiro')
        self.assert_constant_queries(
            reverse('home'),
            lambda: [self.make_public(title=f'Artigo {i}') for i in range(8)],
        )

    def test_category(self):
        self.make_public(title='Primeiro')
        self.assert_constant_queries(
            self.category.get_absolute_url(),
            lambda: [self.make_public(title=f'Artigo {i}') for i in range(8)],
        )

    def test_tag(self):
        self.make_public(title='Primeiro')
        self.assert_constant_queries(
            self.tag.get_absolute_url(),
            lambda: [self.make_public(title=f'Artigo {i}') for i in range(8)],
        )

    def test_author(self):
        self.make_public(title='Primeiro')
        self.assert_constant_queries(
            self.author.get_absolute_url(),
            lambda: [self.make_public(title=f'Artigo {i}') for i in range(8)],
        )

    def test_search(self):
        self.make_public(title='Ração primeira')
        self.assert_constant_queries(
            reverse('article_search') + '?q=racao',
            lambda: [self.make_public(title=f'Ração {i}') for i in range(8)],
        )

    def test_article_with_products(self):
        from products.rendering import sync_article_products

        marketplace = Marketplace.objects.create(name='Loja Exemplo')
        article = self.make_public()

        def inserir(quantos, inicio=0):
            corpo = article.body
            for index in range(inicio, inicio + quantos):
                product = Product.objects.create(
                    name=f'Produto {index}',
                    marketplace=marketplace,
                    product_url='https://loja.exemplo/p',
                    affiliate_url='https://loja.exemplo/p?tag=x',
                )
                corpo += f'<p>[[produto:{product.slug}]]</p>'
            article.body = corpo
            article.save()
            sync_article_products(article)

        inserir(1)
        self.assert_constant_queries(
            article.get_absolute_url(), lambda: inserir(4, inicio=1)
        )

    def test_panel_article_list(self):
        self.client.force_login(self.editor)
        self.make_public(title='Primeiro')
        self.assert_constant_queries(
            reverse('article_list'),
            lambda: [self.make_public(title=f'Artigo {i}') for i in range(8)],
        )


class PrivacyTests(HomologTestCase):
    """O que é guardado e o que não é (RNF-012, RN-026)."""

    def test_no_model_stores_an_ip_address(self):
        from django.apps import apps

        suspeitos = {'ip', 'ip_address', 'remote_addr', 'user_agent'}
        for model in apps.get_models():
            if model._meta.app_label not in {
                'articles', 'analytics', 'contacts', 'authentication', 'images',
                'products', 'marketplaces', 'pages', 'categories', 'tags', 'authors',
            }:
                continue
            campos = {field.name for field in model._meta.get_fields()}
            with self.subTest(model=model.__name__):
                self.assertEqual(campos & suspeitos, set())

    def test_logs_do_not_carry_the_ip(self):
        """O log guarda um código da origem, não o endereço (RNF-017)."""
        create_user('pessoa@exemplo.com', 'Pessoa')
        with self.assertLogs('authentication.views', level='INFO') as registros:
            self.client.post(
                reverse('login'),
                {'username': 'pessoa@exemplo.com', 'password': 'errada'},
                REMOTE_ADDR='203.0.113.7',
            )
        texto = '\n'.join(registros.output)
        self.assertIn('origem', texto)
        self.assertNotIn('203.0.113.7', texto)
        self.assertNotIn('pessoa@exemplo.com', texto)

    def test_purge_respects_the_retention(self):
        article = self.make_public()
        marketplace = Marketplace.objects.create(name='Loja Exemplo')
        product = Product.objects.create(
            name='Ração',
            marketplace=marketplace,
            product_url='https://loja.exemplo/p',
            affiliate_url='https://loja.exemplo/p?tag=x',
        )
        antigo = ProductClick.objects.create(product=product, article=article)
        ProductClick.objects.filter(pk=antigo.pk).update(
            clicked_at=timezone.now() - timedelta(days=400)
        )
        ProductClick.objects.create(product=product, article=article)

        mensagem_antiga = ContactMessage.objects.create(
            name='Antiga', email='a@exemplo.com', message='Oi'
        )
        ContactMessage.objects.filter(pk=mensagem_antiga.pk).update(
            created_at=timezone.now() - timedelta(days=400)
        )
        ContactMessage.objects.create(name='Nova', email='b@exemplo.com', message='Oi')

        call_command('purge_data', verbosity=0)
        self.assertEqual(ProductClick.objects.count(), 1)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_page_points_to_the_privacy_notice(self):
        Page.objects.create(title='Política de Privacidade', slug='privacidade')
        response = self.client.get(reverse('contact'))
        self.assertContains(response, 'Política de Privacidade')
        self.assertContains(response, 'Usamos seus dados apenas para responder')


class MediaOperationTests(HomologTestCase):
    """Limpeza de arquivos sem registro (operação)."""

    def test_lists_orphans_without_deleting(self):
        from django.core.files.base import ContentFile
        from django.core.files.storage import default_storage

        default_storage.save('imagens/solto.webp', ContentFile(b'conteudo'))
        call_command('clean_media', verbosity=0)
        self.assertTrue(default_storage.exists('imagens/solto.webp'))

    def test_apply_removes_only_orphans(self):
        from django.core.files.base import ContentFile
        from django.core.files.storage import default_storage

        default_storage.save('imagens/solto.webp', ContentFile(b'conteudo'))
        usada = MediaImage.objects.get(pk=self.image.pk)

        call_command('clean_media', '--apply', verbosity=0)

        self.assertFalse(default_storage.exists('imagens/solto.webp'))
        self.assertTrue(default_storage.exists(usada.file.name))
        for variant in usada.variants.values():
            self.assertTrue(default_storage.exists(variant['path']))


class ImagePipelineTests(HomologTestCase):
    """Entrega de imagem (RNF-004, RNF-009)."""

    def test_variants_are_rgb_and_smaller_than_the_original(self):
        from PIL import Image

        image = create_image(self.editor, width=1600, height=900)
        for variant in image.variants.values():
            with self.subTest(variant=variant['path']):
                image.file.storage.open(variant['path'])
                with Image.open(image.file.storage.path(variant['path'])) as aberta:
                    self.assertEqual(aberta.mode, 'RGB')
                    self.assertLessEqual(aberta.width, image.width)

    def test_card_image_has_dimensions_and_lazy_loading(self):
        self.make_public()
        html = self.client.get(reverse('home')).content.decode()
        self.assertIn('loading="lazy"', html)
        self.assertIn('width="', html)
        self.assertIn('height="', html)
        self.assertIn('srcset="', html)

    def test_first_screen_image_is_not_lazy(self):
        """A imagem da abertura carrega com prioridade, não preguiçosa (RNF-001)."""
        html = self.client.get(reverse('home')).content.decode()
        abertura = html.split('hero__image')[1][:400]
        self.assertIn('fetchpriority="high"', abertura)
        self.assertNotIn('loading="lazy"', abertura)

    def test_the_hero_image_is_webp(self):
        html = self.client.get(reverse('home')).content.decode()
        self.assertIn('hero-animais-1070.webp', html)
        self.assertNotIn('hero-animais.png', html)


class HealthEndpointTests(HomologTestCase):
    """Verificação de saúde, usada pelo contêiner e pelo monitoramento (RNF-014)."""

    def test_responds_ok_when_everything_answers(self):
        response = self.client.get(reverse('health'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {'estado': 'ok', 'banco': 'ok', 'cache': 'ok'}
        )

    def test_reports_failure_when_the_database_is_out(self):
        from unittest.mock import patch

        with patch('app.views.connection.cursor', side_effect=OSError('banco fora')):
            response = self.client.get(reverse('health'))

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()['banco'], 'falha')

    def test_does_not_leak_details(self):
        corpo = self.client.get(reverse('health')).content.decode()
        for termo in ('Django', 'postgres', 'sqlite', 'versão', 'Traceback'):
            self.assertNotIn(termo.lower(), corpo.lower())

    def test_robots_keeps_it_out_of_the_index(self):
        corpo = self.client.get('/robots.txt').content.decode()
        self.assertIn('Disallow: /saude/', corpo)
