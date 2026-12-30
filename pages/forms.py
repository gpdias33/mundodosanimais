"""Formulários das páginas institucionais e das configurações do site."""

from django import forms

from app.html import sanitize_body, sanitize_text
from images.models import MediaImage

from .models import Page, Redirect, SiteSetting


class PageForm(forms.ModelForm):
    class Meta:
        model = Page
        fields = [
            'title', 'slug', 'body', 'is_published', 'show_in_footer', 'order',
            'seo_title', 'seo_description',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 16}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_in_footer': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'seo_title': forms.TextInput(attrs={'class': 'form-control'}),
            'seo_description': forms.TextInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'slug': 'Deixe vazio para gerar a partir do título. Ex.: `privacidade`.',
        }

    def clean_title(self):
        return sanitize_text(self.cleaned_data['title'])

    def clean_body(self):
        return sanitize_body(self.cleaned_data.get('body', ''))


class SiteSettingForm(forms.ModelForm):
    """Configurações gerais, em registro único (RF-042)."""

    class Meta:
        model = SiteSetting
        fields = [
            'site_name', 'tagline', 'logo', 'contact_email',
            'facebook_url', 'instagram_url', 'youtube_url', 'x_url',
            'commercial_disclosure', 'sensitive_notice', 'privacy_notice',
        ]
        widgets = {
            'site_name': forms.TextInput(attrs={'class': 'form-control'}),
            'tagline': forms.TextInput(attrs={'class': 'form-control'}),
            'logo': forms.Select(attrs={'class': 'form-select'}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'facebook_url': forms.URLInput(attrs={'class': 'form-control'}),
            'instagram_url': forms.URLInput(attrs={'class': 'form-control'}),
            'youtube_url': forms.URLInput(attrs={'class': 'form-control'}),
            'x_url': forms.URLInput(attrs={'class': 'form-control'}),
            'commercial_disclosure': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'sensitive_notice': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'privacy_notice': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['logo'].queryset = MediaImage.objects.all()
        self.fields['logo'].empty_label = '— usar o logotipo do Design System —'


class RedirectForm(forms.ModelForm):
    """Redirecionamento criado à mão, além dos automáticos (RF-038)."""

    class Meta:
        model = Redirect
        fields = ['old_path', 'new_path']
        widgets = {
            'old_path': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '/artigos/endereco-antigo/'}
            ),
            'new_path': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': '/artigos/endereco-novo/'}
            ),
        }
        help_texts = {
            'old_path': 'Endereço que deixou de existir, começando com barra.',
            'new_path': 'Para onde o leitor deve ir.',
        }
