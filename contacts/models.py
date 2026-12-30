"""Mensagens enviadas pelo formulário de contato (RF-009)."""

from django.db import models

from app.html import sanitize_text


class Status(models.TextChoices):
    NEW = 'new', 'Nova'
    IN_PROGRESS = 'in_progress', 'Em atendimento'
    DONE = 'done', 'Respondida'


class ContactMessage(models.Model):
    """Mensagem do leitor. Fica no painel mesmo se o aviso por e-mail falhar."""

    name = models.CharField('nome', max_length=120)
    email = models.EmailField('e-mail')
    subject = models.CharField('assunto', max_length=150, blank=True)
    message = models.TextField('mensagem', max_length=4000)
    status = models.CharField(
        'situação', max_length=12, choices=Status.choices, default=Status.NEW, db_index=True
    )
    created_at = models.DateTimeField('recebida em', auto_now_add=True)

    class Meta:
        verbose_name = 'mensagem de contato'
        verbose_name_plural = 'mensagens de contato'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} · {self.created_at:%d/%m/%Y}'

    def clean(self):
        super().clean()
        self.name = sanitize_text(self.name)
        self.subject = sanitize_text(self.subject)
        self.message = sanitize_text(self.message)
