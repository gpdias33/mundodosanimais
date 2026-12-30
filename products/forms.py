"""Formulário de produto (RF-027, RF-028)."""

from django import forms

from app.html import sanitize_text
from categories.models import Category
from images.models import MediaImage
from marketplaces.models import Marketplace

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name', 'slug', 'marketplace', 'category', 'description', 'image',
            'product_url', 'affiliate_url', 'button_label',
            'price', 'currency', 'price_checked_at', 'notes', 'is_active',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'marketplace': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'image': forms.Select(attrs={'class': 'form-select'}),
            'product_url': forms.URLInput(attrs={'class': 'form-control'}),
            'affiliate_url': forms.URLInput(attrs={'class': 'form-control'}),
            'button_label': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'currency': forms.TextInput(attrs={'class': 'form-control'}),
            'price_checked_at': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
            'slug': 'Deixe vazio para gerar do nome. É ela que vai no texto do artigo.',
            'price': 'Opcional. Só aparece se o marketplace permitir e a verificação '
                     'tiver até 7 dias (RN-019).',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['marketplace'].queryset = Marketplace.objects.filter(is_active=True)
        self.fields['category'].queryset = Category.objects.active().select_related('parent')
        self.fields['category'].empty_label = '— sem categoria —'
        self.fields['image'].queryset = MediaImage.objects.all()
        self.fields['image'].empty_label = '— sem imagem —'

    def clean_name(self):
        return sanitize_text(self.cleaned_data['name'])
