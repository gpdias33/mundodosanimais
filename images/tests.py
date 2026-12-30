"""Testes da biblioteca de imagens (RF-021, RNF-004, RNF-009)."""

import shutil
import tempfile
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from app.testing import create_groups, create_image, create_user, uploaded_image

from .models import MAX_UPLOAD_BYTES, MediaImage, validate_image_upload

MEDIA_FOR_TESTS = tempfile.mkdtemp(prefix='mundodosanimais-testes-')


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class ImageUploadTests(TestCase):
    """Envio: conferência, regravação em WebP e versões redimensionadas."""

    @classmethod
    def setUpTestData(cls):
        create_groups()
        cls.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def test_rejects_a_file_that_is_not_an_image(self):
        fake = SimpleUploadedFile('virus.jpg', b'nao sou imagem', content_type='image/jpeg')
        with self.assertRaises(ValidationError):
            validate_image_upload(fake)

    def test_rejects_a_format_outside_the_list(self):
        buffer = BytesIO()
        Image.new('RGB', (10, 10)).save(buffer, format='BMP')
        bmp = SimpleUploadedFile('imagem.bmp', buffer.getvalue(), content_type='image/bmp')
        with self.assertRaises(ValidationError) as error:
            validate_image_upload(bmp)
        self.assertIn('BMP', str(error.exception))

    def test_rejects_a_file_above_the_limit(self):
        big = SimpleUploadedFile('grande.jpg', b'0' * (MAX_UPLOAD_BYTES + 1))
        with self.assertRaises(ValidationError) as error:
            validate_image_upload(big)
        self.assertIn('limite', str(error.exception))

    def test_accepts_jpeg_png_and_webp(self):
        for image_format, name in (('JPEG', 'a.jpg'), ('PNG', 'a.png'), ('WEBP', 'a.webp')):
            with self.subTest(image_format=image_format):
                self.assertEqual(
                    validate_image_upload(uploaded_image(name, 50, 50, image_format)),
                    image_format,
                )

    def test_upload_is_rewritten_as_webp(self):
        image = create_image(self.writer)
        self.assertTrue(image.file.name.endswith('.webp'))
        image.file.open()
        with Image.open(image.file) as saved:
            self.assertEqual(saved.format, 'WEBP')

    def test_name_is_generated_by_the_system(self):
        image = create_image(self.writer, name='foto-do-cliente.jpg')
        self.assertNotIn('foto-do-cliente', image.file.name)

    def test_metadata_is_removed(self):
        """A imagem é regravada, então nada de EXIF sobrevive (RNF-009)."""
        buffer = BytesIO()
        original = Image.new('RGB', (600, 400), (10, 20, 30))
        exif = original.getexif()
        exif[271] = 'Camera de Teste'
        original.save(buffer, format='JPEG', exif=exif)

        image = MediaImage.objects.create(
            file=SimpleUploadedFile('com-exif.jpg', buffer.getvalue(), content_type='image/jpeg'),
            alt_text='Fundo escuro',
            uploaded_by=self.writer,
        )
        image.file.open()
        with Image.open(image.file) as saved:
            self.assertEqual(dict(saved.getexif()), {})

    def test_large_image_is_reduced(self):
        image = create_image(self.writer, width=2400, height=1600)
        self.assertEqual(image.width, 1600)

    def test_variants_are_generated(self):
        image = create_image(self.writer, width=1200, height=800)
        self.assertEqual(sorted(image.variants), ['1024', '320', '640'])
        self.assertIn('320w', image.srcset)

    def test_small_image_has_no_bigger_variants(self):
        image = create_image(self.writer, width=400, height=300)
        self.assertEqual(sorted(image.variants), ['320'])

    def test_delete_removes_the_files(self):
        image = create_image(self.writer)
        storage = image.file.storage
        paths = [image.file.name] + [item['path'] for item in image.variants.values()]
        image.delete()
        for path in paths:
            self.assertFalse(storage.exists(path), path)


@override_settings(MEDIA_ROOT=MEDIA_FOR_TESTS)
class ImagePanelTests(TestCase):
    """Telas da biblioteca e permissão por perfil."""

    @classmethod
    def setUpTestData(cls):
        create_groups()
        cls.writer = create_user('redator@exemplo.com', 'Redator', group='Redator')
        cls.editor = create_user('editor@exemplo.com', 'Editor', group='Editor')

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_FOR_TESTS, ignore_errors=True)

    def test_writer_uploads(self):
        self.client.force_login(self.writer)
        response = self.client.post(
            reverse('image_create'),
            {
                'file': uploaded_image(),
                'alt_text': 'Cão deitado no gramado',
                'caption': '',
                'credit': '',
                'license': 'Acervo próprio',
            },
        )
        self.assertRedirects(response, reverse('image_list'))
        image = MediaImage.objects.get()
        self.assertEqual(image.uploaded_by, self.writer)

    def test_invalid_upload_shows_the_reason(self):
        """Imagem inválida é recusada com o motivo (US-005)."""
        self.client.force_login(self.writer)
        response = self.client.post(
            reverse('image_create'),
            {
                'file': SimpleUploadedFile('x.jpg', b'nada', content_type='image/jpeg'),
                'alt_text': 'Qualquer coisa',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(MediaImage.objects.count(), 0)
        self.assertContains(response, 'imagem')

    def test_alt_text_is_required(self):
        self.client.force_login(self.writer)
        response = self.client.post(
            reverse('image_create'), {'file': uploaded_image(), 'alt_text': ''}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(MediaImage.objects.count(), 0)

    def test_writer_cannot_delete(self):
        image = create_image(self.writer)
        self.client.force_login(self.writer)
        self.assertEqual(
            self.client.get(reverse('image_delete', args=[image.pk])).status_code, 403
        )

    def test_image_in_use_is_protected(self):
        from articles.models import Article

        image = create_image(self.editor)
        Article.objects.create(title='Com capa', created_by=self.editor, cover=image)

        self.client.force_login(self.editor)
        response = self.client.post(reverse('image_delete', args=[image.pk]), follow=True)
        self.assertTrue(MediaImage.objects.filter(pk=image.pk).exists())
        self.assertContains(response, 'Troque a imagem')

    def test_editor_deletes_unused_image(self):
        image = create_image(self.editor)
        self.client.force_login(self.editor)
        response = self.client.post(reverse('image_delete', args=[image.pk]))
        self.assertRedirects(response, reverse('image_list'))
        self.assertFalse(MediaImage.objects.filter(pk=image.pk).exists())
