"""Telas de autores no painel (RF-020)."""

from django.contrib import messages
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin

from .forms import AuthorForm
from .models import Author


class AuthorListView(SearchableListMixin, PanelViewMixin, ListView):
    permission_required = 'authors.view_author'
    model = Author
    template_name = 'author_list.html'
    context_object_name = 'authors'
    paginate_by = 30
    search_fields = ('name', 'credentials')
    page_title = 'Autores'

    def get_queryset(self):
        return super().get_queryset().select_related('photo').annotate(total=Count('articles'))


class AuthorDetailView(PanelViewMixin, DetailView):
    permission_required = 'authors.view_author'
    model = Author
    template_name = 'author_detail.html'
    context_object_name = 'author'
    page_title = 'Autor'


class AuthorCreateView(PanelFormMixin, CreateView):
    permission_required = 'authors.add_author'
    model = Author
    form_class = AuthorForm
    template_name = 'author_create.html'
    success_url = reverse_lazy('author_list')
    success_message = 'Autor "%(name)s" criado.'
    page_title = 'Novo autor'


class AuthorUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'authors.change_author'
    model = Author
    form_class = AuthorForm
    template_name = 'author_update.html'
    success_url = reverse_lazy('author_list')
    success_message = 'Autor "%(name)s" atualizado.'
    page_title = 'Editar autor'


class AuthorDeleteView(PanelViewMixin, DeleteView):
    """Autor com artigos é protegido: desative em vez de excluir."""

    permission_required = 'authors.delete_author'
    model = Author
    template_name = 'author_delete.html'
    success_url = reverse_lazy('author_list')
    page_title = 'Excluir autor'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.is_in_use:
            total = self.object.articles.count()
            messages.error(
                request,
                f'O autor "{self.object.name}" assina {total} artigo'
                f'{"s" if total > 1 else ""}. Desative o autor em vez de excluí-lo.',
            )
            return redirect('author_delete', pk=self.object.pk)
        messages.success(request, f'Autor "{self.object.name}" excluído.')
        return super().post(request, *args, **kwargs)
