"""Formulário de marketplace (RF-026)."""

from django import forms

from app.html import sanitize_text

from .models import Marketplace


class MarketplaceForm(forms.ModelForm):
    class Meta:
        model = Marketplace
        fields = ['name', 'slug', 'link_mode', 'allows_price', 'disclosure_text', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'link_mode': forms.Select(attrs={'class': 'form-select'}),
            'allows_price': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'disclosure_text': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_name(self):
        return sanitize_text(self.cleaned_data['name'])
