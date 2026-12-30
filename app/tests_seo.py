"""Testes de SEO: metadados, sitemap, robots, dados estruturados e redirecionamentos.

Cobre a US-010 e os RF-034 a RF-038. O teste de pesquisa aprimorada do Google é
externo; aqui garantimos que o JSON-LD é válido e traz os campos que ele exige.
"""

import json
import shutil
import tempfile
from datetime import timedelta

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from app.seo import shorten
from app.testing import create_groups, create_image, create_user
from articles.models import Article, Status
from authors.models import Author
from categories.models import Category
from pages.models import Page, Redirect, SiteSetting, normalize_path, record_move
from tags.models import Tag

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-seo-')


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class SeoTestCase(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def setUp(self):
        cache.clear()
        create_groups()
        self.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        self.dogs = Category.objects.create(name='Cães', order=1)
        self.breeds = Category.objects.create(name='Raças', parent=self.dogs)
        self.author = Author.objects.create(name='Ana Lima', credentials='Veterinária')
        self.image = create_image(self.editor, alt_text='Cão no gramado')
        self.tag = Tag.objects.create(name='Filhotes')

    def make_public(self, title='Como escolher a ração', **extra):
        fields = {
            'title': title,
            'summary': 'Guia curto para escolher a ração certa para cada fase da vida.',
            'body': '<p>Comece pela idade do animal.</p>',
            'category': self.dogs,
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

    def head_of(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response, response.content.decode()

    def structured_data(self, html):
        start = html.index('<script type="application/ld+json">') + len(
            '<script type="application/ld+json">'
        )
        end = html.index('</script>', start)
        return json.loads(html[start:end])


class MetadataTests(SeoTestCase):
    """Título e descrição, automáticos quando vazios (RF-034, US-010)."""

    def test_article_uses_title_and_summary_when_seo_is_empty(self):
        article = self.make_public()
        _, html = self.head_of(article.get_absolute_url())
        self.assertIn(f'<title>{article.title}</title>', html)
        self.assertIn(f'content="{article.summary}"', html)

    def test_manual_seo_fields_win(self):
        article = self.make_public(
            seo_title='Ração de filhote: o guia',
            seo_description='Como escolher sem errar.',
        )
        _, html = self.head_of(article.get_absolute_url())
        self.assertIn('<title>Ração de filhote: o guia</title>', html)
        self.assertIn('content="Como escolher sem errar."', html)

    def test_title_and_description_respect_the_limits(self):
        article = self.make_public(
            title='Palavra ' * 20,
            summary='Frase comprida. ' * 40,
        )
        _, html = self.head_of(article.get_absolute_url())
        title = html.split('<title>')[1].split('</title>')[0]
        description = html.split('name="description" content="')[1].split('"')[0]
        self.assertLessEqual(len(title), 70)
        self.assertLessEqual(len(description), 160)
        self.assertTrue(title.endswith('…'))

    def test_shorten_does_not_cut_a_word(self):
        self.assertEqual(shorten('um dois tres quatro', 12), 'um dois…')
        self.assertEqual(shorten('curto', 50), 'curto')

    def test_category_and_page_have_metadata(self):
        self.dogs.description = 'Tudo sobre a vida com cães.'
        self.dogs.save()
        _, html = self.head_of(self.dogs.get_absolute_url())
        self.assertIn('<title>Cães</title>', html)
        self.assertIn('Tudo sobre a vida com cães.', html)

        page = Page.objects.create(title='Sobre', slug='sobre', body='<p>Quem somos.</p>')
        _, html = self.head_of(page.get_absolute_url())
        self.assertIn('<title>Sobre</title>', html)
        self.assertIn('content="Quem somos."', html)

    def test_home_uses_the_site_settings(self):
        _, html = self.head_of(reverse('home'))
        self.assertIn('Mundo dos Animais', html)


class CanonicalAndOpenGraphTests(SeoTestCase):
    """URL canônica e metadados de compartilhamento (RF-035)."""

    def test_canonical_is_absolute(self):
        article = self.make_public()
        _, html = self.head_of(article.get_absolute_url())
        self.assertIn(
            f'<link rel="canonical" href="http://testserver{article.get_absolute_url()}">',
            html,
        )

    def test_each_listing_page_is_canonical_to_itself(self):
        for index in range(13):
            self.make_public(title=f'Artigo {index}')
        _, html = self.head_of(f'{self.dogs.get_absolute_url()}?page=2')
        self.assertIn(
            f'<link rel="canonical" href="http://testserver{self.dogs.get_absolute_url()}?page=2">',
            html,
        )

    def test_search_canonical_drops_the_term(self):
        _, html = self.head_of(reverse('article_search') + '?q=racao')
        self.assertIn(
            f'<link rel="canonical" href="http://testserver{reverse("article_search")}">', html
        )

    def test_open_graph_tags(self):
        article = self.make_public()
        _, html = self.head_of(article.get_absolute_url())
        self.assertIn('property="og:type" content="article"', html)
        self.assertIn(f'property="og:title" content="{article.title}"', html)
        self.assertIn('property="og:locale" content="pt_BR"', html)
        self.assertIn('property="og:image" content="http://testserver/media/', html)
        self.assertIn('name="twitter:card" content="summary_large_image"', html)

    def test_page_without_image_uses_the_simple_card(self):
        page = Page.objects.create(title='Sobre', slug='sobre', body='<p>Quem somos.</p>')
        _, html = self.head_of(page.get_absolute_url())
        self.assertIn('name="twitter:card" content="summary"', html)
        self.assertNotIn('og:image', html)

    def test_search_results_are_noindex(self):
        _, html = self.head_of(reverse('article_search') + '?q=racao')
        self.assertIn('name="robots" content="noindex, follow"', html)

    def test_preview_of_a_draft_is_noindex(self):
        article = Article.objects.create(title='Rascunho', created_by=self.editor)
        self.client.force_login(self.editor)
        _, html = self.head_of(article.get_absolute_url())
        self.assertIn('noindex, nofollow', html)

    def test_public_article_is_indexable(self):
        article = self.make_public()
        _, html = self.head_of(article.get_absolute_url())
        self.assertNotIn('name="robots"', html)


class StructuredDataTests(SeoTestCase):
    """`BlogPosting`, `BreadcrumbList` e `Organization` (RF-037)."""

    def test_article_structured_data(self):
        article = self.make_public(category=self.breeds)
        _, html = self.head_of(article.get_absolute_url())
        data = self.structured_data(html)

        self.assertEqual(data['@context'], 'https://schema.org')
        types = [item['@type'] for item in data['@graph']]
        self.assertEqual(types, ['Organization', 'BlogPosting', 'BreadcrumbList'])

        posting = data['@graph'][1]
        self.assertEqual(posting['headline'], article.title)
        self.assertEqual(posting['author']['name'], 'Ana Lima')
        self.assertEqual(posting['author']['jobTitle'], 'Veterinária')
        self.assertIn('datePublished', posting)
        self.assertIn('dateModified', posting)
        self.assertTrue(posting['image'][0].startswith('http://testserver/media/'))
        self.assertEqual(posting['articleSection'], 'Raças')
        self.assertEqual(posting['keywords'], ['Filhotes'])
        self.assertEqual(posting['publisher']['@id'], data['@graph'][0]['@id'])

    def test_breadcrumb_positions_follow_the_trail(self):
        article = self.make_public(category=self.breeds)
        _, html = self.head_of(article.get_absolute_url())
        trail = self.structured_data(html)['@graph'][2]['itemListElement']

        self.assertEqual([item['position'] for item in trail], [1, 2, 3, 4])
        self.assertEqual([item['name'] for item in trail],
                         ['Início', 'Cães', 'Raças', article.title])
        self.assertTrue(trail[0]['item'].startswith('http://testserver/'))

    def test_modified_date_uses_the_relevant_revision(self):
        article = self.make_public()
        article.content_updated_at = timezone.now()
        article.save()
        _, html = self.head_of(article.get_absolute_url())
        posting = self.structured_data(html)['@graph'][1]
        self.assertNotEqual(posting['datePublished'], posting['dateModified'])

    def test_organization_on_every_page(self):
        setting = SiteSetting.load()
        setting.instagram_url = 'https://instagram.com/mundodosanimais'
        setting.contact_email = 'contato@exemplo.com'
        setting.save()

        for url in (reverse('home'), self.dogs.get_absolute_url(), reverse('contact')):
            with self.subTest(url=url):
                _, html = self.head_of(url)
                organization = self.structured_data(html)['@graph'][0]
                self.assertEqual(organization['@type'], 'Organization')
                self.assertEqual(organization['name'], 'Mundo dos Animais')
                self.assertEqual(
                    organization['sameAs'], ['https://instagram.com/mundodosanimais']
                )

    def test_author_page_has_person(self):
        self.author.bio = 'Atende cães e gatos há doze anos.'
        self.author.save()
        _, html = self.head_of(self.author.get_absolute_url())
        types = [item['@type'] for item in self.structured_data(html)['@graph']]
        self.assertIn('Person', types)

    def test_script_cannot_be_closed_by_content(self):
        """Conteúdo com `</script>` não quebra o bloco de dados estruturados."""
        article = self.make_public(title='Cuidado com </script> no título')
        _, html = self.head_of(article.get_absolute_url())
        self.assertNotIn('</script> no título', html.split('application/ld+json')[1][:400])
        self.structured_data(html)  # continua sendo JSON válido


class SitemapTests(SeoTestCase):
    """Sitemap XML dinâmico (RF-036, US-010)."""

    def test_index_lists_the_sections(self):
        response = self.client.get('/sitemap.xml')
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        for section in ('artigos', 'categorias', 'institucionais', 'paginas-fixas'):
            self.assertIn(f'sitemap-{section}.xml', body)

    def test_only_public_articles(self):
        public = self.make_public(title='Publicado')
        draft = Article.objects.create(title='Rascunho', created_by=self.editor)
        archived = self.make_public(title='Arquivado', status=Status.ARCHIVED)

        body = self.client.get('/sitemap-artigos.xml').content.decode()
        self.assertIn(public.get_absolute_url(), body)
        self.assertNotIn(draft.get_absolute_url(), body)
        self.assertNotIn(archived.get_absolute_url(), body)

    def test_scheduled_appears_only_after_the_time(self):
        article = self.make_public(
            title='Agendado',
            status=Status.SCHEDULED,
            publish_at=timezone.now() + timedelta(hours=2),
        )
        body = self.client.get('/sitemap-artigos.xml').content.decode()
        self.assertNotIn(article.get_absolute_url(), body)

        article.publish_at = timezone.now() - timedelta(minutes=1)
        article.save()
        body = self.client.get('/sitemap-artigos.xml').content.decode()
        self.assertIn(article.get_absolute_url(), body)

    def test_new_article_is_in_the_sitemap_right_away(self):
        """O sitemap é montado a cada pedido, então não há espera (US-010)."""
        self.client.get('/sitemap-artigos.xml')
        article = self.make_public(title='Recém-publicado')
        body = self.client.get('/sitemap-artigos.xml').content.decode()
        self.assertIn(article.get_absolute_url(), body)

    def test_lastmod_uses_the_relevant_revision(self):
        article = self.make_public()
        article.content_updated_at = timezone.now()
        article.save()
        body = self.client.get('/sitemap-artigos.xml').content.decode()
        self.assertIn('<lastmod>', body)

    def test_unpublished_page_is_out(self):
        Page.objects.create(title='Sobre', slug='sobre')
        hidden = Page.objects.create(title='Anuncie', slug='anuncie', is_published=False)
        body = self.client.get('/sitemap-institucionais.xml').content.decode()
        self.assertIn('/sobre/', body)
        self.assertNotIn(hidden.get_absolute_url(), body)

    def test_tag_without_public_article_is_out(self):
        Tag.objects.create(name='Sem uso')
        self.make_public()
        body = self.client.get('/sitemap-tags.xml').content.decode()
        self.assertIn('/tags/filhotes/', body)
        self.assertNotIn('/tags/sem-uso/', body)

    def test_inactive_category_is_out(self):
        self.breeds.is_active = False
        self.breeds.save()
        body = self.client.get('/sitemap-categorias.xml').content.decode()
        self.assertIn('/categorias/caes/', body)
        self.assertNotIn('/categorias/caes/racas/', body)


class RobotsTests(SeoTestCase):
    """`robots.txt` (RF-036)."""

    def test_content(self):
        response = self.client.get('/robots.txt')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/plain')

        body = response.content.decode()
        self.assertIn('Disallow: /painel/', body)
        self.assertIn('Disallow: /django-admin/', body)
        self.assertIn('Disallow: /busca/', body)
        self.assertIn('Sitemap: http://testserver/sitemap.xml', body)


class RedirectTests(SeoTestCase):
    """Redirecionamento 301 ao mudar o endereço (RF-038, RN-014)."""

    def test_changing_the_slug_of_a_published_article_creates_a_redirect(self):
        article = self.make_public()
        old_url = article.get_absolute_url()

        article.slug = 'racao-ideal-para-filhotes'
        article.save()
        article.record_slug_change(self.editor, 'como-escolher-a-racao')

        response = self.client.get(old_url)
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, article.get_absolute_url())
        self.assertEqual(self.client.get(article.get_absolute_url()).status_code, 200)

    def test_draft_slug_change_creates_no_redirect(self):
        article = Article.objects.create(title='Rascunho', created_by=self.editor)
        article.slug = 'outro-endereco'
        article.save()
        article.record_slug_change(self.editor, 'rascunho')
        self.assertEqual(Redirect.objects.count(), 0)

    def test_redirects_do_not_form_chains(self):
        """A → B e depois B → C deixa A apontando direto para C (RN-014)."""
        article = self.make_public()
        first = article.get_absolute_url()

        article.slug = 'segundo-endereco'
        article.save()
        article.record_slug_change(self.editor, 'como-escolher-a-racao')
        second = article.get_absolute_url()

        article.slug = 'terceiro-endereco'
        article.save()
        article.record_slug_change(self.editor, 'segundo-endereco')
        third = article.get_absolute_url()

        self.assertEqual(Redirect.objects.get(old_path=first).new_path, third)
        self.assertEqual(Redirect.objects.get(old_path=second).new_path, third)
        self.assertEqual(self.client.get(first).url, third)

    def test_a_reserved_address_cannot_be_used_by_another_article(self):
        article = self.make_public()
        old_slug = article.slug
        article.slug = 'endereco-novo'
        article.save()
        article.record_slug_change(self.editor, old_slug)

        other = Article(title='Outro artigo', created_by=self.editor, slug=old_slug)
        with self.assertRaises(ValidationError) as error:
            other.full_clean(exclude=['created_by'])
        self.assertIn('reservado', str(error.exception))

    def test_the_article_can_go_back_to_its_own_old_address(self):
        article = self.make_public()
        old_slug = article.slug
        article.slug = 'endereco-novo'
        article.save()
        article.record_slug_change(self.editor, old_slug)

        article.slug = old_slug
        article.full_clean(exclude=['created_by'])
        article.save()
        article.record_slug_change(self.editor, 'endereco-novo')

        self.assertFalse(Redirect.objects.filter(old_path=article.get_absolute_url()).exists())
        self.assertEqual(self.client.get(article.get_absolute_url()).status_code, 200)

    def test_page_slug_change_creates_a_redirect(self):
        page = Page.objects.create(title='Sobre', slug='sobre', body='<p>Quem somos.</p>')
        page.slug = 'sobre-o-blog'
        page.save()

        response = self.client.get('/sobre/')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, '/sobre-o-blog/')

    def test_unpublished_page_slug_change_creates_nothing(self):
        page = Page.objects.create(title='Anuncie', slug='anuncie', is_published=False)
        page.slug = 'anuncie-conosco'
        page.save()
        self.assertEqual(Redirect.objects.count(), 0)

    def test_query_string_is_kept(self):
        record_move('/artigos/antigo/', '/artigos/novo/')
        response = self.client.get('/artigos/antigo/?utm_source=newsletter')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, '/artigos/novo/?utm_source=newsletter')

    def test_existing_pages_are_not_touched(self):
        article = self.make_public()
        record_move(article.get_absolute_url(), '/artigos/outro/')
        # A página existe, então ela responde antes do redirecionamento.
        self.assertEqual(self.client.get(article.get_absolute_url()).status_code, 200)

    def test_unknown_address_is_still_404(self):
        self.assertEqual(self.client.get('/artigos/nunca-existiu/').status_code, 404)

    def test_paths_are_normalized(self):
        redirect = Redirect.objects.create(old_path='artigos/antigo', new_path='artigos/novo')
        self.assertEqual(redirect.old_path, '/artigos/antigo/')
        self.assertEqual(redirect.new_path, '/artigos/novo/')
        self.assertEqual(normalize_path('/ja-certo/'), '/ja-certo/')

    def test_redirect_to_itself_is_rejected(self):
        redirect = Redirect(old_path='/mesmo/', new_path='/mesmo/')
        with self.assertRaises(ValidationError):
            redirect.full_clean()

    def test_archived_article_with_replacement_still_wins(self):
        """O 301 do arquivamento (RN-008) continua valendo sobre a tabela."""
        replacement = self.make_public(title='Versão nova')
        article = self.make_public(status=Status.ARCHIVED, replacement=replacement)
        response = self.client.get(article.get_absolute_url())
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response.url, replacement.get_absolute_url())


class RedirectPanelTests(SeoTestCase):
    """Tela de redirecionamentos no painel."""

    def setUp(self):
        super().setUp()
        self.administrator = create_user('admin@exemplo.com', 'Admin', group='Administrador')

    def test_administrator_sees_the_list(self):
        record_move('/artigos/antigo/', '/artigos/novo/')
        self.client.force_login(self.administrator)
        response = self.client.get(reverse('redirect_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '/artigos/antigo/')

    def test_editor_has_no_access(self):
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(reverse('redirect_list')).status_code, 403)

    def test_administrator_creates_one_by_hand(self):
        self.client.force_login(self.administrator)
        response = self.client.post(
            reverse('redirect_create'),
            {'old_path': '/antigo/', 'new_path': '/novo/'},
        )
        self.assertRedirects(response, reverse('redirect_list'))
        self.assertTrue(Redirect.objects.filter(old_path='/antigo/').exists())

    def test_administrator_deletes_one(self):
        redirect = record_move('/antigo/', '/novo/')
        self.client.force_login(self.administrator)
        response = self.client.post(reverse('redirect_delete', args=[redirect.pk]))
        self.assertRedirects(response, reverse('redirect_list'))
        self.assertFalse(Redirect.objects.filter(pk=redirect.pk).exists())
