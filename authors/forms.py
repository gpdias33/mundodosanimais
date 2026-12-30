"""Formulário de autor (RF-020)."""

from django import forms

from app.html import sanitize_text
from images.models import MediaImage

from .models import Author


class AuthorForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = ['name', 'slug', 'credentials', 'bio', 'photo', 'user', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'credentials': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'photo': forms.Select(attrs={'class': 'form-select'}),
            'user': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        help_texts = {
            'slug': 'Deixe vazio para gerar a partir do nome (RF-033).',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['photo'].queryset = MediaImage.objects.all()
        self.fields['photo'].empty_label = '— sem foto —'
        self.fields['user'].empty_label = '— sem conta no sistema —'

    def clean_name(self):
        return sanitize_text(self.cleaned_data['name'])
