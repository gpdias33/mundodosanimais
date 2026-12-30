"""Telas de artigos no painel: cadastro, revisão, agendamento e destaques.

Cada view confere login e permissão no servidor. O redator só alcança os próprios
artigos em rascunho (RN-003): a URL de outro artigo responde 403, não só some do menu
(US-005, US-011).
"""

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin
from products.rendering import sync_article_products

from .forms import ArchiveForm, ArticleForm, ArticleSourceFormSet, TransitionForm
from .models import Article, Status

PUBLISH_PERMISSION = 'articles.publish_article'


class ArticleScopeMixin:
    """Limita o alcance do redator aos próprios artigos (RN-003)."""

    def get_base_queryset(self):
        queryset = Article.objects.select_related('category', 'author', 'cover', 'created_by')
        if self.request.user.has_perm(PUBLISH_PERMISSION):
            return queryset
        return queryset.filter(created_by=self.request.user)

    def get_article(self, pk):
        """Busca o artigo e responde 403, não 404, quando é de outra pessoa (US-005)."""
        article = get_object_or_404(
            Article.objects.select_related('category', 'author', 'cover', 'created_by'), pk=pk
        )
        if (
            not self.request.user.has_perm(PUBLISH_PERMISSION)
            and article.created_by_id != self.request.user.pk
        ):
            raise PermissionDenied('Este artigo é de outro redator.')
        return article


class ArticleListView(ArticleScopeMixin, SearchableListMixin, PanelViewMixin, ListView):
    """Lista com filtro por situação, categoria e texto (RF-013)."""

    permission_required = 'articles.view_article'
    template_name = 'article_list.html'
    context_object_name = 'articles'
    paginate_by = 20
    search_fields = ('search_title', 'search_text')
    page_title = 'Artigos'

    def get_queryset(self):
        self.queryset = self.get_base_queryset()
        queryset = super().get_queryset()

        status = self.request.GET.get('status')
        if status in Status.values:
            queryset = queryset.filter(status=status)

        category = self.request.GET.get('categoria')
        if category and category.isdigit():
            queryset = queryset.filter(category_id=int(category))

        return queryset

    def get_context_data(self, **kwargs):
        from categories.models import Category

        context = super().get_context_data(**kwargs)
        context['statuses'] = Status.choices
        context['current_status'] = self.request.GET.get('status', '')
        context['categories'] = Category.objects.select_related('parent')
        context['current_category'] = self.request.GET.get('categoria', '')
        return context


class ArticleDetailView(ArticleScopeMixin, PanelViewMixin, DetailView):
    """Tela do artigo: situação, o que falta, histórico e ações (RF-024)."""

    permission_required = 'articles.view_article'
    template_name = 'article_detail.html'
    context_object_name = 'article'
    page_title = 'Artigo'

    def get_object(self, queryset=None):
        return self.get_article(self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.object
        context['missing'] = article.missing_requirements()
        context['transitions'] = article.available_transitions(self.request.user)
        context['transition_form'] = TransitionForm(article=article, user=self.request.user)
        context['events'] = article.events.select_related('user')
        context['sources'] = article.sources.all()
        context['can_edit'] = Article.objects.editable_by(self.request.user).filter(
            pk=article.pk
        ).exists()
        if article.status == Status.PUBLISHED and self.request.user.has_perm(PUBLISH_PERMISSION):
            context['archive_form'] = ArchiveForm(article=article)
        return context


class ArticleCreateView(PanelFormMixin, CreateView):
    """Novo artigo. Nasce como rascunho, com o título bastando (US-005)."""

    permission_required = 'articles.add_article'
    model = Article
    form_class = ArticleForm
    template_name = 'article_create.html'
    success_message = 'Rascunho "%(title)s" criado.'
    page_title = 'Novo artigo'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        sync_article_products(self.object, form.cleaned_data.get('end_products'))
        return response

    def get_success_url(self):
        return reverse('article_update', args=[self.object.pk])


class ArticleUpdateView(ArticleScopeMixin, PanelFormMixin, UpdateView):
    """Edição do artigo e das fontes, com registro de troca de endereço (RF-024)."""

    permission_required = 'articles.change_article'
    model = Article
    form_class = ArticleForm
    template_name = 'article_update.html'
    success_message = 'Artigo "%(title)s" salvo.'
    page_title = 'Editar artigo'

    def get_object(self, queryset=None):
        article = self.get_article(self.kwargs['pk'])
        if not Article.objects.editable_by(self.request.user).filter(pk=article.pk).exists():
            raise PermissionDenied(
                'Durante a revisão, o artigo fica bloqueado para o redator (RN-003).'
            )
        return article

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault('sources', self._source_formset())
        context['article'] = self.object
        return context

    def _source_formset(self, data=None):
        return ArticleSourceFormSet(data, instance=self.object, prefix='fontes')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        # Guardado antes de validar: o ModelForm já grava o slug novo na instância
        # durante o `is_valid`.
        self.old_slug = self.object.slug
        form = self.get_form()
        sources = self._source_formset(request.POST)

        if form.is_valid() and sources.is_valid():
            return self.forms_valid(form, sources)
        return self.render_to_response(self.get_context_data(form=form, sources=sources))

    @transaction.atomic
    def forms_valid(self, form, sources):
        response = super().form_valid(form)
        sources.instance = self.object
        sources.save()
        self.object.record_slug_change(self.request.user, self.old_slug)
        # Mantém `ArticleProduct` igual ao que o artigo usa (RF-029).
        sync_article_products(self.object, form.cleaned_data.get('end_products'))
        return response

    def get_success_url(self):
        return reverse('article_detail', args=[self.object.pk])


class ArticlePreviewView(ArticleScopeMixin, PanelViewMixin, DetailView):
    """Pré-visualização restrita a quem pode ver o artigo (RF-017)."""

    permission_required = 'articles.preview_article'
    template_name = 'article_preview.html'
    context_object_name = 'article'
    page_title = 'Pré-visualização'

    def get_object(self, queryset=None):
        return self.get_article(self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sources'] = self.object.sources.all()
        return context


class ArticleTransitionView(ArticleScopeMixin, PanelViewMixin, View):
    """Aplica uma mudança de situação (RF-015, RF-016, RF-018)."""

    permission_required = 'articles.view_article'

    def post(self, request, pk):
        article = self.get_article(pk)
        form = TransitionForm(request.POST, article=article, user=request.user)

        if not form.is_valid():
            for errors in form.errors.values():
                for error in errors:
                    messages.error(request, error)
            return redirect('article_detail', pk=pk)

        try:
            event = article.transition_to(
                form.cleaned_data['to_status'],
                request.user,
                comment=form.cleaned_data['comment'],
                publish_at=form.cleaned_data['publish_at'],
                relevant_update=form.cleaned_data['relevant_update'],
            )
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return redirect('article_detail', pk=pk)

        messages.success(
            request,
            f'Artigo agora está em "{event.get_to_status_display()}".',
        )
        return redirect('article_detail', pk=pk)


class ArticleArchiveView(PanelViewMixin, View):
    """Arquivamento, com substituto opcional (RN-008, RN-009)."""

    permission_required = PUBLISH_PERMISSION

    def post(self, request, pk):
        article = get_object_or_404(Article, pk=pk)
        form = ArchiveForm(request.POST, article=article)

        if not form.is_valid():
            messages.error(request, 'Escolha um substituto válido ou deixe vazio.')
            return redirect('article_detail', pk=pk)

        try:
            article.replacement = form.cleaned_data['replacement']
            article.transition_to(Status.ARCHIVED, request.user)
        except ValidationError as error:
            for message in error.messages:
                messages.error(request, message)
            return redirect('article_detail', pk=pk)

        messages.success(request, 'Artigo arquivado. Ele sai das listagens e da busca.')
        return redirect('article_detail', pk=pk)


class ArticleFeaturedView(PanelViewMixin, ListView):
    """Marcar e ordenar os destaques (RF-022)."""

    permission_required = 'articles.feature_article'
    template_name = 'article_featured.html'
    context_object_name = 'articles'
    page_title = 'Destaques'

    def get_queryset(self):
        return (
            Article.objects.filter(is_featured=True)
            .select_related('category', 'author')
            .order_by('featured_order', '-publish_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['candidates'] = Article.objects.public().filter(is_featured=False)
        return context

    def post(self, request, *args, **kwargs):
        """Grava a nova ordem e as marcações enviadas pela tela."""
        with transaction.atomic():
            for article in Article.objects.filter(is_featured=True):
                raw = request.POST.get(f'ordem-{article.pk}', '').strip()
                article.featured_order = int(raw) if raw.isdigit() else None
                article.save(update_fields=['featured_order'])

            added = request.POST.getlist('destacar')
            if added:
                Article.objects.public().filter(pk__in=added).update(is_featured=True)

            removed = request.POST.getlist('remover')
            if removed:
                Article.objects.filter(pk__in=removed).update(
                    is_featured=False, featured_order=None
                )

        messages.success(request, 'Destaques atualizados.')
        return HttpResponseRedirect(reverse_lazy('article_featured'))
