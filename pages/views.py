"""Páginas institucionais: tela pública e telas do painel (RF-008, RF-042)."""

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from app import seo
from app.mixins import PanelFormMixin, PanelViewMixin

from .forms import PageForm, RedirectForm, SiteSettingForm
from .models import Page, Redirect, SiteSetting


class PagePublicDetailView(seo.SeoMixin, DetailView):
    """Página institucional publicada (RF-008)."""

    template_name = 'page_public_detail.html'
    context_object_name = 'page'

    def get_queryset(self):
        return Page.objects.published()

    def get_seo_title(self):
        return self.object.meta_title

    def get_seo_description(self):
        return self.object.meta_description

    def get_seo_structured_data(self, context):
        return [
            seo.breadcrumbs(
                self.request,
                [('Início', '/'), (self.object.title, self.object.get_absolute_url())],
            )
        ]


class PageListView(PanelViewMixin, ListView):
    permission_required = 'pages.view_page'
    model = Page
    template_name = 'page_list.html'
    context_object_name = 'pages'
    page_title = 'Páginas'


class PageCreateView(PanelFormMixin, CreateView):
    permission_required = 'pages.add_page'
    model = Page
    form_class = PageForm
    template_name = 'page_create.html'
    success_url = reverse_lazy('page_list')
    success_message = 'Página "%(title)s" criada.'
    page_title = 'Nova página'


class PageUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'pages.change_page'
    model = Page
    form_class = PageForm
    template_name = 'page_update.html'
    success_url = reverse_lazy('page_list')
    success_message = 'Página "%(title)s" atualizada.'
    page_title = 'Editar página'


class PageDeleteView(PanelViewMixin, DeleteView):
    permission_required = 'pages.delete_page'
    model = Page
    template_name = 'page_delete.html'
    context_object_name = 'page'
    success_url = reverse_lazy('page_list')
    page_title = 'Excluir página'

    def form_valid(self, form):
        messages.success(self.request, f'Página "{self.object.title}" excluída.')
        return super().form_valid(form)


class SiteSettingUpdateView(PanelFormMixin, UpdateView):
    """Configurações gerais do site, restritas ao Administrador (RF-042)."""

    permission_required = 'pages.change_sitesetting'
    model = SiteSetting
    form_class = SiteSettingForm
    template_name = 'sitesetting_update.html'
    success_url = reverse_lazy('site_setting')
    success_message = 'Configurações salvas.'
    page_title = 'Configurações'

    def get_object(self, queryset=None):
        return SiteSetting.load()


class RequiredPagesView(PanelViewMixin, ListView):
    """Cria de uma vez as páginas que o rodapé espera (RF-008)."""

    permission_required = 'pages.add_page'
    model = Page
    template_name = 'page_list.html'

    def post(self, request, *args, **kwargs):
        from .models import REQUIRED_SLUGS

        created = []
        titles = {
            'sobre': 'Sobre',
            'contato': 'Contato',
            'anuncie': 'Anuncie',
            'privacidade': 'Política de Privacidade',
            'cookies': 'Política de Cookies',
            'termos': 'Termos de Uso',
        }
        for order, slug in enumerate(REQUIRED_SLUGS):
            if not Page.objects.filter(slug=slug).exists():
                Page.objects.create(
                    title=titles[slug], slug=slug, order=order, is_published=False
                )
                created.append(titles[slug])

        if created:
            messages.success(
                request,
                'Criadas como rascunho (não publicadas): ' + ', '.join(created) + '.',
            )
        else:
            messages.info(request, 'As páginas institucionais já existem.')
        return redirect('page_list')


class RedirectListView(PanelViewMixin, ListView):
    """Redirecionamentos criados pelas mudanças de endereço (RF-038)."""

    permission_required = 'pages.view_redirect'
    model = Redirect
    template_name = 'redirect_list.html'
    context_object_name = 'redirects'
    paginate_by = 30
    page_title = 'Redirecionamentos'


class RedirectCreateView(PanelFormMixin, CreateView):
    permission_required = 'pages.add_redirect'
    model = Redirect
    form_class = RedirectForm
    template_name = 'redirect_create.html'
    success_url = reverse_lazy('redirect_list')
    success_message = 'Redirecionamento criado.'
    page_title = 'Novo redirecionamento'


class RedirectDeleteView(PanelViewMixin, DeleteView):
    permission_required = 'pages.delete_redirect'
    model = Redirect
    template_name = 'redirect_delete.html'
    context_object_name = 'redirect_rule'
    success_url = reverse_lazy('redirect_list')
    page_title = 'Excluir redirecionamento'

    def form_valid(self, form):
        messages.success(self.request, 'Redirecionamento excluído.')
        return super().form_valid(form)
