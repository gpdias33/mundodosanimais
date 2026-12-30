"""Formulário de tag (RF-019)."""

from django import forms

from app.html import sanitize_text

from .models import Tag


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ['name', 'slug']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'slug': 'Deixe vazio para gerar a partir do nome (RF-033).',
        }

    def clean_name(self):
        return sanitize_text(self.cleaned_data['name'])
