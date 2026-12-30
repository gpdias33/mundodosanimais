"""Formulário público de contato, com antispam (RF-009, RNF-011).

O campo oculto `site` é uma armadilha: pessoas não o veem nem o preenchem, robôs
costumam preencher. O limite de envios por hora fica na view.
"""

from django import forms

from app.html import sanitize_text

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Nome, e-mail e mensagem obrigatórios (US-004)."""

    site = forms.CharField(
        label='Não preencha este campo',
        required=False,
        widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}),
    )

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'autocomplete': 'email'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
        }
        labels = {
            'name': 'Nome',
            'email': 'E-mail',
            'subject': 'Assunto',
            'message': 'Mensagem',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['subject'].required = False
        self.fields['message'].required = True

    def clean_name(self):
        name = sanitize_text(self.cleaned_data['name'])
        if not name:
            raise forms.ValidationError('Informe o seu nome.')
        return name

    def clean_message(self):
        message = sanitize_text(self.cleaned_data['message'])
        if not message:
            raise forms.ValidationError('Escreva a sua mensagem.')
        return message

    def clean_site(self):
        """A armadilha precisa continuar vazia."""
        if self.cleaned_data.get('site'):
            raise forms.ValidationError('Envio recusado.')
        return ''
