"""Formulário de categoria (RF-019)."""

from django import forms

from .models import Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = [
            'name', 'parent', 'slug', 'description', 'order', 'is_active',
            'seo_title', 'seo_description',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autofocus': True}),
            'parent': forms.Select(attrs={'class': 'form-select'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'order': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'seo_title': forms.TextInput(attrs={'class': 'form-control'}),
            'seo_description': forms.TextInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'slug': 'Deixe vazio para gerar a partir do nome (RF-033).',
            'seo_title': 'Opcional: quando vazio, o nome da categoria é usado.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Só categorias principais podem ser mãe: isso garante os dois níveis (RF-019).
        parents = Category.objects.roots()
        if self.instance.pk:
            parents = parents.exclude(pk=self.instance.pk)
            if self.instance.children.exists():
                self.fields['parent'].disabled = True
                self.fields['parent'].help_text = (
                    'Esta categoria tem subcategorias, então não pode virar subcategoria.'
                )
        self.fields['parent'].queryset = parents
        self.fields['parent'].empty_label = '— categoria principal —'
