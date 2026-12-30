"""Testes de categorias (RF-019, RN-010 a RN-013)."""

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from app.testing import create_groups, create_user

from .models import Category


class CategoryModelTests(TestCase):
    def setUp(self):
        self.dogs = Category.objects.create(name='Cães')

    def test_slug_from_name(self):
        self.assertEqual(self.dogs.slug, 'caes')

    def test_two_levels_are_allowed(self):
        breeds = Category(name='Raças', parent=self.dogs)
        breeds.full_clean()
        breeds.save()
        self.assertEqual(breeds.level, 2)

    def test_third_level_is_blocked(self):
        breeds = Category.objects.create(name='Raças', parent=self.dogs)
        small = Category(name='Pequeno porte', parent=breeds)
        with self.assertRaises(ValidationError) as error:
            small.full_clean()
        self.assertIn('parent', error.exception.message_dict)

    def test_category_with_children_cannot_become_a_child(self):
        Category.objects.create(name='Raças', parent=self.dogs)
        cats = Category.objects.create(name='Gatos')
        self.dogs.parent = cats
        with self.assertRaises(ValidationError):
            self.dogs.full_clean()

    def test_same_slug_in_different_levels(self):
        """O slug é único dentro do mesmo nível (seção 11 do PRD)."""
        cats = Category.objects.create(name='Gatos')
        first = Category.objects.create(name='Saúde', parent=self.dogs)
        second = Category.objects.create(name='Saúde', parent=cats)
        self.assertEqual(first.slug, 'saude')
        self.assertEqual(second.slug, 'saude')

    def test_root_slug_is_unique(self):
        second = Category.objects.create(name='Caes')
        self.assertEqual(second.slug, 'caes-2')

    def test_self_and_descendants(self):
        breeds = Category.objects.create(name='Raças', parent=self.dogs)
        self.assertEqual(
            set(self.dogs.self_and_descendants()),
            {self.dogs, breeds},
        )

    def test_in_use_with_children(self):
        Category.objects.create(name='Raças', parent=self.dogs)
        self.assertTrue(self.dogs.is_in_use)

    def test_description_is_sanitized(self):
        category = Category(name='Peixes', description='<script>alert(1)</script>Água doce')
        category.full_clean()
        self.assertEqual(category.description, 'Água doce')


class CategoryPanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        create_groups()
        cls.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')
        cls.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')

    def test_editor_creates_category(self):
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('category_create'),
            {'name': 'Cavalos', 'slug': '', 'description': '', 'order': 0, 'is_active': 'on'},
        )
        self.assertRedirects(response, reverse('category_list'))
        self.assertTrue(Category.objects.filter(slug='cavalos').exists())

    def test_new_active_category_appears_in_the_list(self):
        """Uma nova categoria ativa aparece sem alterar código (US-007)."""
        Category.objects.create(name='Galinhas')
        self.client.force_login(self.editor)
        response = self.client.get(reverse('category_list'))
        self.assertContains(response, 'Galinhas')

    def test_writer_cannot_create(self):
        self.client.force_login(self.writer)
        response = self.client.get(reverse('category_create'))
        self.assertEqual(response.status_code, 403)

    def test_writer_can_read(self):
        self.client.force_login(self.writer)
        self.assertEqual(self.client.get(reverse('category_list')).status_code, 200)

    def test_delete_blocked_shows_article_count(self):
        from articles.models import Article

        category = Category.objects.create(name='Cães')
        Article.objects.create(title='Banho no cão', created_by=self.editor, category=category)

        self.client.force_login(self.editor)
        response = self.client.get(reverse('category_delete', args=[category.pk]))
        self.assertContains(response, '1 artigo')

        response = self.client.post(reverse('category_delete', args=[category.pk]), follow=True)
        self.assertTrue(Category.objects.filter(pk=category.pk).exists())
        self.assertContains(response, 'Mova o conteúdo ou desative')

    def test_delete_without_use(self):
        category = Category.objects.create(name='Peixes')
        self.client.force_login(self.editor)
        response = self.client.post(reverse('category_delete', args=[category.pk]))
        self.assertRedirects(response, reverse('category_list'))
        self.assertFalse(Category.objects.filter(pk=category.pk).exists())

    def test_parent_choices_only_root_categories(self):
        dogs = Category.objects.create(name='Cães')
        Category.objects.create(name='Raças', parent=dogs)

        self.client.force_login(self.editor)
        response = self.client.get(reverse('category_create'))
        choices = list(response.context['form'].fields['parent'].queryset)
        self.assertEqual(choices, [dogs])
