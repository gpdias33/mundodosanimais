"""Formulários do artigo, das fontes e das mudanças de situação."""

from django import forms
from django.utils import timezone

from app.html import sanitize_body, sanitize_text
from authors.models import Author
from categories.models import Category
from images.models import MediaImage
from products.models import Placement, Product

from .models import Article, ArticleSource, Status

FEATURE_PERMISSION = 'articles.feature_article'


class ArticleForm(forms.ModelForm):
    """Criação e edição do artigo (RF-013, RF-014).

    Um rascunho pode ser salvo só com o título (US-005). O que falta para publicar é
    cobrado na hora da transição, não aqui.
    """

    end_products = forms.ModelMultipleChoiceField(
        label='Produtos no bloco final',
        queryset=Product.objects.none(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': 6}),
        help_text=(
            'Aparecem depois do texto. Para inserir um produto no meio do texto, '
            'escreva [[produto:referencia]] no conteúdo (RF-029).'
        ),
    )

    class Meta:
        model = Article
        fields = [
            'title', 'slug', 'summary', 'body',
            'category', 'tags', 'author', 'cover',
            'is_sensitive', 'reviewer_name', 'reviewer_credentials',
            'related', 'is_featured', 'featured_order',
            'seo_title', 'seo_description',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'summary': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 18}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'tags': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 8}),
            'author': forms.Select(attrs={'class': 'form-select'}),
            'cover': forms.Select(attrs={'class': 'form-select'}),
            'is_sensitive': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'reviewer_name': forms.TextInput(attrs={'class': 'form-control'}),
            'reviewer_credentials': forms.TextInput(attrs={'class': 'form-control'}),
            'related': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 6}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'featured_order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'seo_title': forms.TextInput(attrs={'class': 'form-control'}),
            'seo_description': forms.TextInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'body': 'Aceita subtítulos, listas, citações, tabelas, links, imagens e vídeo '
                    'do YouTube ou Vimeo. O que não for permitido é removido ao salvar.',
            'seo_title': 'Opcional: quando vazio, o título do artigo é usado.',
            'seo_description': 'Opcional: quando vazia, o resumo é usado.',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

        self.fields['category'].queryset = Category.objects.active().select_related('parent')
        self.fields['category'].empty_label = '— escolha a categoria —'
        self.fields['author'].queryset = Author.objects.filter(is_active=True)
        self.fields['author'].empty_label = '— escolha o autor —'
        self.fields['cover'].queryset = MediaImage.objects.all()
        self.fields['cover'].empty_label = '— sem imagem de destaque —'

        related = Article.objects.exclude(status=Status.ARCHIVED)
        if self.instance.pk:
            related = related.exclude(pk=self.instance.pk)
        self.fields['related'].queryset = related

        # Só o título é obrigatório no formulário: o resto é cobrado ao sair do
        # rascunho (RN-005), com a lista do que falta.
        for name, field in self.fields.items():
            if name != 'title':
                field.required = False

        self.fields['end_products'].queryset = Product.objects.active().select_related(
            'marketplace'
        )
        if self.instance.pk:
            self.initial['end_products'] = [
                item.product_id
                for item in self.instance.article_products.filter(placement=Placement.AT_END)
            ]

        # Destaque é decisão do editor (RF-022).
        if user is not None and not user.has_perm(FEATURE_PERMISSION):
            self.fields.pop('is_featured')
            self.fields.pop('featured_order')

    def clean_title(self):
        return sanitize_text(self.cleaned_data['title'])

    def clean_summary(self):
        return sanitize_text(self.cleaned_data.get('summary', ''))

    def clean_body(self):
        return sanitize_body(self.cleaned_data.get('body', ''))

    def clean_related(self):
        related = self.cleaned_data.get('related')
        if related and len(related) > 4:
            raise forms.ValidationError('Escolha no máximo 4 artigos relacionados (RF-005).')
        return related


class ArticleSourceForm(forms.ModelForm):
    """Fonte citada pelo artigo (RF-023)."""

    class Meta:
        model = ArticleSource
        fields = ['title', 'url', 'publisher', 'accessed_at']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'url': forms.URLInput(attrs={'class': 'form-control'}),
            'publisher': forms.TextInput(attrs={'class': 'form-control'}),
            'accessed_at': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'
            ),
        }


ArticleSourceFormSet = forms.inlineformset_factory(
    Article,
    ArticleSource,
    form=ArticleSourceForm,
    extra=1,
    can_delete=True,
)


class TransitionForm(forms.Form):
    """Mudança de situação feita pelo painel (RF-015, RF-016, RF-018)."""

    to_status = forms.ChoiceField(label='Nova situação', choices=Status.choices)
    publish_at = forms.DateTimeField(
        label='Publicar em',
        required=False,
        widget=forms.DateTimeInput(
            attrs={'class': 'form-control', 'type': 'datetime-local'},
            format='%Y-%m-%dT%H:%M',
        ),
        help_text='Horário de Brasília. Obrigatório para agendar.',
    )
    comment = forms.CharField(
        label='Comentário',
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        help_text='Obrigatório ao devolver o artigo ao redator (RF-018).',
    )
    relevant_update = forms.BooleanField(
        label='Marcar como revisão relevante',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        help_text='Só então a data de atualização muda para o leitor (RN-007).',
    )

    def __init__(self, *args, article=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.article = article
        self.user = user
        if article is not None and user is not None:
            available = article.available_transitions(user)
            self.fields['to_status'].choices = [
                (status, transition.label) for status, transition in available.items()
            ]
            self.fields['to_status'].widget.attrs['class'] = 'form-select'

    def clean_comment(self):
        return sanitize_text(self.cleaned_data.get('comment', ''))

    def clean_publish_at(self):
        publish_at = self.cleaned_data.get('publish_at')
        if publish_at and timezone.is_naive(publish_at):
            publish_at = timezone.make_aware(publish_at)
        return publish_at


class ArchiveForm(forms.Form):
    """Arquivamento, com substituto opcional para o redirecionamento (RN-008)."""

    replacement = forms.ModelChoiceField(
        label='Artigo substituto',
        queryset=Article.objects.none(),
        required=False,
        empty_label='— sem substituto: a URL responde 410 —',
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text='Com substituto, a URL antiga passa a redirecionar para ele.',
    )

    def __init__(self, *args, article=None, **kwargs):
        super().__init__(*args, **kwargs)
        queryset = Article.objects.public()
        if article is not None:
            queryset = queryset.exclude(pk=article.pk)
        self.fields['replacement'].queryset = queryset
