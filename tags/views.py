"""Telas de tags no painel (RF-019)."""

from django.contrib import messages
from django.db.models import Count
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin

from .forms import TagForm
from .models import Tag


class TagListView(SearchableListMixin, PanelViewMixin, ListView):
    permission_required = 'tags.view_tag'
    model = Tag
    template_name = 'tag_list.html'
    context_object_name = 'tags'
    paginate_by = 30
    search_fields = ('name',)
    page_title = 'Tags'

    def get_queryset(self):
        return super().get_queryset().annotate(total=Count('articles'))


class TagCreateView(PanelFormMixin, CreateView):
    permission_required = 'tags.add_tag'
    model = Tag
    form_class = TagForm
    template_name = 'tag_create.html'
    success_url = reverse_lazy('tag_list')
    success_message = 'Tag "%(name)s" criada.'
    page_title = 'Nova tag'


class TagUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'tags.change_tag'
    model = Tag
    form_class = TagForm
    template_name = 'tag_update.html'
    success_url = reverse_lazy('tag_list')
    success_message = 'Tag "%(name)s" atualizada.'
    page_title = 'Editar tag'


class TagDeleteView(PanelViewMixin, DeleteView):
    """Excluir a tag remove só o vínculo com os artigos (seção 11 do PRD)."""

    permission_required = 'tags.delete_tag'
    model = Tag
    template_name = 'tag_delete.html'
    success_url = reverse_lazy('tag_list')
    page_title = 'Excluir tag'

    def form_valid(self, form):
        messages.success(self.request, f'Tag "{self.object.name}" excluída.')
        return super().form_valid(form)
