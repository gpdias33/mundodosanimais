"""Testes do portal público: home, listagens, artigo, busca e erros.

Cobre as histórias US-001 a US-004 (RF-001 a RF-011, RF-041). O que depende de
tela — largura, teclado e leitura no celular — é conferido no navegador; aqui ficam
as garantias que o código pode dar sozinho.
"""

import shutil
import tempfile
from datetime import timedelta

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from analytics.models import ArticleViewDaily
from app.testing import create_groups, create_image, create_user
from articles.models import Article, ArticleSource, Status
from authors.models import Author
from categories.models import Category
from pages.models import Page, SiteSetting
from tags.models import Tag

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-publico-')

NAVIGATOR = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15'


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class PublicTestCase(TestCase):
    """Base com categorias, autor e artigos públicos."""

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        # O cache de memória sobrevive entre testes: limpar evita que configurações e
        # contagens de um teste apareçam no seguinte.
        cache.clear()
        create_groups()
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.dogs = Category.objects.create(name='Cães', order=1)
        self.breeds = Category.objects.create(name='Raças', parent=self.dogs)
        self.cats = Category.objects.create(name='Gatos', order=2)
        self.author = Author.objects.create(name='Ana Lima', credentials='Veterinária')
        self.image = create_image(self.editor, alt_text='Cão no gramado')
        self.tag = Tag.objects.create(name='Filhotes')

    def make_public(self, title='Como escolher a ração', category=None, **extra):
        fields = {
            'title': title,
            'summary': 'Guia curto para escolher a ração certa.',
            'body': '<p>Comece pela idade do animal.</p>',
            'category': category or self.dogs,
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


class HomeTests(PublicTestCase):
    """Página inicial (RF-001, US-001)."""

    def test_home_shows_only_public_articles(self):
        public = self.make_public()
        draft = Article.objects.create(title='Rascunho escondido', created_by=self.editor)

        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, public.title)
        self.assertNotContains(response, draft.title)

    def test_empty_block_does_not_appear(self):
        """Um bloco sem conteúdo não aparece (US-001)."""
        response = self.client.get(reverse('home'))
        self.assertNotContains(response, 'Destaques')
        self.assertNotContains(response, 'Mais lidos')
        self.assertContains(response, 'Ainda não há artigos publicados')

    def test_featured_block_appears_with_order(self):
        second = self.make_public(title='Segundo', is_featured=True, featured_order=2)
        first = self.make_public(title='Primeiro', is_featured=True, featured_order=1)

        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Destaques')
        body = response.content.decode()
        self.assertLess(body.index(first.title), body.index(second.title))

    def test_popular_block_uses_daily_totals(self):
        article = self.make_public()
        ArticleViewDaily.objects.create(article=article, date=timezone.localdate(), count=12)

        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Mais lidos')

    def test_categories_appear_in_the_menu(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Cães')
        self.assertContains(response, 'Gatos')

    def test_inactive_category_is_hidden(self):
        self.cats.is_active = False
        self.cats.save()
        response = self.client.get(reverse('home'))
        self.assertNotContains(response, 'Gatos')


class CategoryPageTests(PublicTestCase):
    """Categoria e subcategoria (RF-002, RN-011, US-001)."""

    def test_category_includes_subcategory_articles(self):
        own = self.make_public(title='Artigo da categoria')
        child = self.make_public(title='Artigo da subcategoria', category=self.breeds)

        response = self.client.get(self.dogs.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, own.title)
        self.assertContains(response, child.title)

    def test_subcategory_shows_only_its_own(self):
        own = self.make_public(title='Artigo da categoria')
        child = self.make_public(title='Artigo da subcategoria', category=self.breeds)

        response = self.client.get(self.breeds.get_absolute_url())
        self.assertContains(response, child.title)
        self.assertNotContains(response, own.title)

    def test_subcategory_url_has_two_levels(self):
        self.assertEqual(self.breeds.get_absolute_url(), '/categorias/caes/racas/')

    def test_wrong_parent_is_404(self):
        response = self.client.get('/categorias/gatos/racas/')
        self.assertEqual(response.status_code, 404)

    def test_inactive_category_is_404(self):
        self.dogs.is_active = False
        self.dogs.save()
        response = self.client.get('/categorias/caes/')
        self.assertEqual(response.status_code, 404)

    def test_empty_category_suggests_others(self):
        """Categoria sem artigos mostra mensagem e links para outras (US-001)."""
        response = self.client.get(self.cats.get_absolute_url())
        self.assertContains(response, 'Ainda não há artigos nesta categoria')
        self.assertContains(response, 'Veja outras categorias')

    def test_twelve_articles_per_page(self):
        for index in range(13):
            self.make_public(title=f'Artigo {index}')

        response = self.client.get(self.dogs.get_absolute_url())
        self.assertEqual(len(response.context['articles']), 12)
        self.assertTrue(response.context['page_obj'].has_next())

    def test_page_that_does_not_exist_is_404(self):
        self.make_public()
        response = self.client.get(self.dogs.get_absolute_url(), {'page': '9'})
        self.assertEqual(response.status_code, 404)

    def test_listing_query_count_does_not_grow(self):
        """O número de consultas por listagem é constante (RNF-003)."""
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.make_public(title='Primeiro')
        SiteSetting.load()  # o primeiro acesso cria o registro; não conta na medição
        cache.clear()
        with CaptureQueriesContext(connection) as first:
            self.client.get(self.dogs.get_absolute_url())

        for index in range(10):
            self.make_public(title=f'Mais um {index}')
        cache.clear()
        with CaptureQueriesContext(connection) as later:
            self.client.get(self.dogs.get_absolute_url())

        self.assertEqual(len(later), len(first), 'a listagem consulta por item')


class ArticlePageTests(PublicTestCase):
    """Página do artigo (RF-004 a RF-006, US-002)."""

    def test_public_article_opens(self):
        article = self.make_public()
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, article.title)
        self.assertContains(response, 'Comece pela idade do animal')

    def test_author_and_date_appear(self):
        article = self.make_public()
        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'Ana Lima')
        # A data é exibida em America/Sao_Paulo, não em UTC (seção 10 do PRD).
        local = timezone.localtime(article.publish_at)
        self.assertContains(response, local.strftime('%d/%m/%Y'))

    def test_updated_date_appears_only_when_it_exists(self):
        article = self.make_public()
        response = self.client.get(article.get_absolute_url())
        self.assertNotContains(response, 'atualizado em')

        article.content_updated_at = timezone.now()
        article.save()
        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'atualizado em')

    def test_draft_is_404_for_visitors(self):
        """A URL de artigo não público responde 404 (RN-001)."""
        article = Article.objects.create(title='Rascunho', created_by=self.editor)
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_scheduled_in_the_future_is_404(self):
        article = self.make_public(title='Agendado', status=Status.SCHEDULED)
        article.publish_at = timezone.now() + timedelta(days=1)
        article.save()
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 404)

    def test_editor_sees_the_preview_of_a_draft(self):
        article = Article.objects.create(title='Rascunho', created_by=self.editor)
        self.client.force_login(self.editor)
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ainda não é público')
        self.assertContains(response, 'noindex')

    def test_archived_without_replacement_is_410(self):
        article = self.make_public(status=Status.ARCHIVED)
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 410)
        self.assertContains(response, 'foi retirado', status_code=410)

    def test_archived_with_replacement_is_301(self):
        replacement = self.make_public(title='Versão nova')
        article = self.make_public(status=Status.ARCHIVED, replacement=replacement)

        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, replacement.get_absolute_url())

    def test_sensitive_article_shows_the_warning(self):
        article = self.make_public(
            is_sensitive=True,
            reviewer_name='Ricardo Cardoso',
            reviewer_credentials='Técnico Veterinário',
        )
        ArticleSource.objects.create(article=article, title='Manual do MAPA')

        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'Ricardo Cardoso')
        self.assertContains(response, 'médico-veterinário')
        self.assertContains(response, 'Manual do MAPA')

    def test_share_links_use_the_canonical_url(self):
        """O botão do WhatsApp abre com o título e a URL canônica (US-002)."""
        article = self.make_public()
        response = self.client.get(article.get_absolute_url())
        body = response.content.decode()
        self.assertIn('api.whatsapp.com/send', body)
        self.assertIn('facebook.com/sharer', body)
        self.assertIn('twitter.com/intent/tweet', body)
        self.assertIn('Copiar link', body)
        self.assertIn('artigos%2Fcomo-escolher-a-racao', body)

    def test_breadcrumbs_show_the_category_trail(self):
        article = self.make_public(category=self.breeds)
        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, 'Trilha de navegação')
        self.assertContains(response, 'Raças')
        self.assertContains(response, 'Cães')

    def test_tags_link_to_the_tag_page(self):
        article = self.make_public()
        response = self.client.get(article.get_absolute_url())
        self.assertContains(response, self.tag.get_absolute_url())


class RelatedArticlesTests(PublicTestCase):
    """Relacionados: escolhidos à mão primeiro (RF-005, US-002)."""

    def test_manual_choice_comes_first(self):
        chosen = self.make_public(title='Escolhido à mão', category=self.cats)
        article = self.make_public()
        article.related.add(chosen)

        response = self.client.get(article.get_absolute_url())
        related = list(response.context['related_articles'])
        self.assertEqual(related[0], chosen)

    def test_falls_back_to_same_category(self):
        same = self.make_public(title='Mesma categoria')
        article = self.make_public()

        response = self.client.get(article.get_absolute_url())
        self.assertIn(same, response.context['related_articles'])

    def test_never_includes_itself_or_non_public(self):
        draft = Article.objects.create(
            title='Rascunho', created_by=self.editor, category=self.dogs
        )
        article = self.make_public()
        article.related.add(draft)

        response = self.client.get(article.get_absolute_url())
        related = list(response.context['related_articles'])
        self.assertNotIn(article, related)
        self.assertNotIn(draft, related)

    def test_at_most_four(self):
        for index in range(8):
            self.make_public(title=f'Relacionado {index}')
        article = self.make_public(title='Principal')

        response = self.client.get(article.get_absolute_url())
        self.assertLessEqual(len(response.context['related_articles']), 4)


class ViewCountTests(PublicTestCase):
    """Contagem de visualizações (RF-041, RN-023, RN-026)."""

    def test_a_visit_counts_once(self):
        article = self.make_public()
        self.client.get(article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR)
        self.assertEqual(ArticleViewDaily.objects.get(article=article).count, 1)

    def test_repeat_within_thirty_minutes_counts_once(self):
        article = self.make_public()
        for _ in range(3):
            self.client.get(article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR)
        self.assertEqual(ArticleViewDaily.objects.get(article=article).count, 1)

    def test_bots_do_not_count(self):
        article = self.make_public()
        self.client.get(
            article.get_absolute_url(), HTTP_USER_AGENT='Mozilla/5.0 (compatible; Googlebot/2.1)'
        )
        self.assertEqual(ArticleViewDaily.objects.count(), 0)

    def test_internal_users_do_not_count(self):
        article = self.make_public()
        self.client.force_login(self.editor)
        self.client.get(article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR)
        self.assertEqual(ArticleViewDaily.objects.count(), 0)

    def test_no_ip_is_stored(self):
        article = self.make_public()
        self.client.get(
            article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR, REMOTE_ADDR='203.0.113.7'
        )
        row = ArticleViewDaily.objects.get(article=article)
        self.assertNotIn('203.0.113.7', str(row.__dict__))

    def test_different_readers_count_separately(self):
        article = self.make_public()
        self.client.get(
            article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR, REMOTE_ADDR='203.0.113.7'
        )
        self.client.get(
            article.get_absolute_url(), HTTP_USER_AGENT=NAVIGATOR, REMOTE_ADDR='203.0.113.8'
        )
        self.assertEqual(ArticleViewDaily.objects.get(article=article).count, 2)


class SearchTests(PublicTestCase):
    """Busca (RF-007, US-003)."""

    def setUp(self):
        super().setUp()
        self.racao = self.make_public(title='Ração para filhotes')
        self.banho = Article.objects.create(
            title='Banho em gatos',
            summary='Como dar banho sem estresse.',
            body='<p>Deixe a ração longe da banheira.</p>',
            category=self.cats,
            author=self.author,
            cover=self.image,
            created_by=self.editor,
            status=Status.PUBLISHED,
            publish_at=timezone.now() - timedelta(hours=2),
        )

    def test_search_without_accents_finds_the_article(self):
        """"racao" encontra artigos com "ração" (US-003)."""
        response = self.client.get(reverse('article_search'), {'q': 'racao'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ração para filhotes')

    def test_title_match_comes_before_body_match(self):
        response = self.client.get(reverse('article_search'), {'q': 'racao'})
        results = list(response.context['articles'])
        self.assertEqual(results[0], self.racao)
        self.assertIn(self.banho, results)

    def test_empty_search_does_not_fail(self):
        response = self.client.get(reverse('article_search'), {'q': ''})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Digite uma palavra')

    def test_search_without_results_suggests_categories(self):
        response = self.client.get(reverse('article_search'), {'q': 'tratores'})
        self.assertContains(response, 'Nenhum artigo encontrado')
        self.assertContains(response, 'navegar por categoria')

    def test_results_page_is_noindex(self):
        response = self.client.get(reverse('article_search'), {'q': 'racao'})
        self.assertContains(response, 'noindex')

    def test_search_by_category_name(self):
        response = self.client.get(reverse('article_search'), {'q': 'Gatos'})
        self.assertContains(response, 'Banho em gatos')

    def test_search_by_tag_name(self):
        response = self.client.get(reverse('article_search'), {'q': 'Filhotes'})
        self.assertContains(response, 'Ração para filhotes')

    def test_non_public_articles_are_not_found(self):
        Article.objects.create(
            title='Rascunho sobre ração', created_by=self.editor, status=Status.DRAFT
        )
        response = self.client.get(reverse('article_search'), {'q': 'racao'})
        self.assertNotContains(response, 'Rascunho sobre ração')


class TagAndAuthorPageTests(PublicTestCase):
    """Páginas de tag e de autor (RF-003, RF-011)."""

    def test_tag_page_lists_articles(self):
        article = self.make_public()
        response = self.client.get(self.tag.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, article.title)

    def test_unknown_tag_is_404(self):
        self.assertEqual(self.client.get('/tags/inexistente/').status_code, 404)

    def test_author_page_shows_bio_and_articles(self):
        self.author.bio = 'Atua com animais domésticos há dez anos.'
        self.author.save()
        article = self.make_public()

        response = self.client.get(self.author.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Atua com animais domésticos')
        self.assertContains(response, article.title)

    def test_inactive_author_is_404(self):
        self.author.is_active = False
        self.author.save()
        self.assertEqual(self.client.get(self.author.get_absolute_url()).status_code, 404)


class InstitutionalPageTests(PublicTestCase):
    """Páginas institucionais (RF-008)."""

    def test_published_page_opens(self):
        page = Page.objects.create(
            title='Sobre', slug='sobre', body='<p>Quem somos.</p>'
        )
        response = self.client.get(page.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Quem somos')

    def test_unpublished_page_is_404(self):
        page = Page.objects.create(title='Anuncie', slug='anuncie', is_published=False)
        self.assertEqual(self.client.get('/anuncie/').status_code, 404)
        self.assertFalse(page.is_published)

    def test_pages_appear_in_the_footer(self):
        Page.objects.create(title='Política de Privacidade', slug='privacidade')
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Política de Privacidade')

    def test_unknown_page_is_404(self):
        self.assertEqual(self.client.get('/nao-existe/').status_code, 404)

    def test_page_url_does_not_shadow_fixed_routes(self):
        """A rota genérica fica por último: /painel/ e /busca/ continuam valendo."""
        Page.objects.create(title='Busca falsa', slug='busca')
        response = self.client.get(reverse('article_search'))
        self.assertTemplateUsed(response, 'article_search.html')


class ErrorPageTests(PublicTestCase):
    """404 personalizada (RF-010)."""

    def test_404_offers_search_and_categories(self):
        response = self.client.get('/endereco-que-nao-existe/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Buscar no blog', status_code=404)
        self.assertContains(response, 'Cães', status_code=404)


class LayoutTests(PublicTestCase):
    """Peças visuais vindas do Design System (seção 9 do PRD)."""

    def test_topbar_shows_contact_and_social(self):
        setting = SiteSetting.load()
        setting.contact_email = 'contato@exemplo.com'
        setting.instagram_url = 'https://instagram.com/mundodosanimais'
        setting.save()

        response = self.client.get(reverse('home'))
        self.assertContains(response, 'topbar__tagline')
        self.assertContains(response, 'contato@exemplo.com')
        self.assertContains(response, 'https://instagram.com/mundodosanimais')

    def test_home_opens_with_the_hero(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'hero__title')
        self.assertContains(response, 'images/hero-animais-1070.webp')
        self.assertContains(response, 'artigos-recentes')

    def test_category_strip_uses_the_illustrations(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Escolha a espécie')
        self.assertContains(response, 'images/categorias/caes.png')
        self.assertContains(response, 'images/categorias/gatos.png')

    def test_category_without_illustration_falls_back_to_the_paw(self):
        Category.objects.create(name='Cavalos', order=9)
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Cavalos')
        self.assertNotContains(response, 'images/categorias/cavalos.png')
        self.assertContains(response, 'paw-icon')

    def test_inner_pages_open_with_the_band(self):
        page = Page.objects.create(title='Sobre', slug='sobre', body='<p>Quem somos.</p>')
        for url in (self.dogs.get_absolute_url(), page.get_absolute_url(), reverse('contact')):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertContains(response, 'page-header__title')
                self.assertContains(response, 'Trilha de navegação')

    def test_brand_falls_back_to_the_site_name(self):
        """Sem logotipo em Configurações, a marca é o nome do site."""
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'wordmark__text')
        self.assertNotContains(response, 'images/logo.png')

    def test_brand_uses_the_configured_logo(self):
        setting = SiteSetting.load()
        setting.logo = self.image
        setting.save()

        response = self.client.get(reverse('home'))
        self.assertContains(response, self.image.file.url)


class TemplateHygieneTests(PublicTestCase):
    """Comentário de template não pode vazar para a página.

    O `{# ... #}` do Django só vale em uma linha: escrito em duas, ele aparece como
    texto na tela. Este teste pega esse descuido em qualquer página.
    """

    def test_no_template_comment_reaches_the_page(self):
        article = self.make_public()
        Page.objects.create(title='Sobre', slug='sobre', body='<p>Quem somos.</p>')

        paths = [
            reverse('home'),
            self.dogs.get_absolute_url(),
            self.tag.get_absolute_url(),
            self.author.get_absolute_url(),
            article.get_absolute_url(),
            reverse('article_search') + '?q=racao',
            reverse('contact'),
            '/sobre/',
        ]
        for path in paths:
            with self.subTest(path=path):
                body = self.client.get(path).content.decode()
                self.assertNotIn('{#', body)
                self.assertNotIn('#}', body)

    def test_panel_pages_too(self):
        self.client.force_login(self.editor)
        for path in (reverse('panel_home'), reverse('article_list')):
            with self.subTest(path=path):
                self.assertNotIn('{#', self.client.get(path).content.decode())


class SiteSettingTests(PublicTestCase):
    """Configurações gerais aplicadas ao site (RF-042)."""

    def test_defaults_are_created_on_first_use(self):
        SiteSetting.objects.all().delete()
        setting = SiteSetting.load()
        self.assertEqual(setting.site_name, 'Mundo dos Animais')

    def test_name_and_tagline_reach_the_pages(self):
        setting = SiteSetting.load()
        setting.site_name = 'Mundo dos Bichos'
        setting.tagline = 'Outra frase.'
        setting.save()

        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Mundo dos Bichos')
        self.assertContains(response, 'Outra frase.')

    def test_only_one_record(self):
        from django.core.exceptions import ValidationError

        SiteSetting.load()
        with self.assertRaises(ValidationError):
            SiteSetting(site_name='Outro').full_clean()

    def test_social_links_only_when_filled(self):
        setting = SiteSetting.load()
        self.assertEqual(setting.social_links, [])

        setting.instagram_url = 'https://instagram.com/mundodosanimais'
        setting.save()
        self.assertEqual(
            SiteSetting.load().social_links,
            [('Instagram', 'https://instagram.com/mundodosanimais')],
        )
