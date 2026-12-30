"""Envio e edição de imagens da biblioteca (RF-021)."""

from django import forms

from app.html import sanitize_text

from .models import MediaImage, validate_image_upload


class MediaImageForm(forms.ModelForm):
    """Envio: o arquivo é conferido pelo conteúdo antes de ser aceito."""

    class Meta:
        model = MediaImage
        fields = ['file', 'alt_text', 'caption', 'credit', 'license']
        widgets = {
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/jpeg,image/png,image/webp',
            }),
            'alt_text': forms.TextInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={'class': 'form-control'}),
            'credit': forms.TextInput(attrs={'class': 'form-control'}),
            'license': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_file(self):
        uploaded = self.cleaned_data['file']
        # Arquivo já gravado e não trocado: nada a conferir de novo.
        if hasattr(uploaded, 'content_type') or hasattr(uploaded, 'temporary_file_path'):
            validate_image_upload(uploaded)
        return uploaded

    def clean_alt_text(self):
        return sanitize_text(self.cleaned_data['alt_text'])


class MediaImageDetailsForm(forms.ModelForm):
    """Edição apenas dos dados: o arquivo não é trocado depois do envio."""

    class Meta(MediaImageForm.Meta):
        fields = ['alt_text', 'caption', 'credit', 'license']
