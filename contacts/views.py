"""Formulário público de contato e mensagens no painel (RF-009)."""

import logging

from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from app import seo
from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin
from pages.models import Page
from services.notify import notify_contact_message

from .forms import ContactForm
from .models import ContactMessage, Status

logger = logging.getLogger(__name__)

# RNF-011: no máximo 5 envios por hora por origem.
SUBMIT_LIMIT = 5
SUBMIT_WINDOW_SECONDS = 3600


def _origin_key(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    origin = forwarded.split(',')[0].strip() or request.META.get('REMOTE_ADDR', '')
    return f'contato:{origin}'


class ContactView(seo.SeoMixin, CreateView):
    """Envia a mensagem e confirma em outra URL, para recarregar não reenviar."""

    model = ContactMessage
    form_class = ContactForm
    template_name = 'contact_form.html'
    success_url = reverse_lazy('contact_done')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page'] = Page.objects.published().filter(slug='contato').first()
        context['privacy_page'] = (
            Page.objects.published().filter(slug='privacidade').first()
        )
        return context

    def get_seo_title(self):
        return 'Contato'

    def get_seo_description(self):
        return 'Envie uma dúvida, sugestão ou correção sobre um artigo.'

    def get_seo_structured_data(self, context):
        return [
            seo.breadcrumbs(self.request, [('Início', '/'), ('Contato', reverse('contact'))])
        ]

    def form_valid(self, form):
        key = _origin_key(self.request)
        if cache.get(key, 0) >= SUBMIT_LIMIT:
            form.add_error(
                None,
                'Recebemos muitas mensagens desta origem na última hora. '
                f'Tente mais tarde ou escreva para {settings.CONTACT_EMAIL}.',
            )
            logger.warning('Formulário de contato bloqueado por limite de envios.')
            return self.form_invalid(form)

        response = super().form_valid(form)

        try:
            cache.incr(key)
        except ValueError:
            cache.set(key, 1, SUBMIT_WINDOW_SECONDS)

        # A mensagem já está salva: o aviso por e-mail é um extra (US-004).
        notify_contact_message(self.object)
        return response


class ContactDoneView(seo.SeoMixin, TemplateView):
    """Confirmação do envio (US-004)."""

    template_name = 'contact_done.html'
    seo_title = 'Mensagem enviada'
    seo_robots = 'noindex, follow'


class ContactMessageListView(SearchableListMixin, PanelViewMixin, ListView):
    """Mensagens recebidas, restritas ao Administrador (seção 3 do PRD)."""

    permission_required = 'contacts.view_contactmessage'
    model = ContactMessage
    template_name = 'contactmessage_list.html'
    context_object_name = 'contact_messages'
    paginate_by = 20
    search_fields = ('name', 'email', 'subject', 'message')
    page_title = 'Mensagens de contato'

    def get_queryset(self):
        queryset = super().get_queryset()
        status = self.request.GET.get('status')
        if status in Status.values:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = Status.choices
        context['current_status'] = self.request.GET.get('status', '')
        return context


class ContactMessageDetailView(PanelViewMixin, DetailView):
    permission_required = 'contacts.view_contactmessage'
    model = ContactMessage
    template_name = 'contactmessage_detail.html'
    context_object_name = 'contact_message'
    page_title = 'Mensagem de contato'


class ContactMessageStatusView(PanelFormMixin, UpdateView):
    """Muda apenas a situação do atendimento."""

    permission_required = 'contacts.change_contactmessage'
    model = ContactMessage
    fields = ['status']
    template_name = 'contactmessage_detail.html'
    context_object_name = 'contact_message'

    def form_valid(self, form):
        messages.success(self.request, 'Situação atualizada.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('contact_message_detail', args=[self.object.pk])
