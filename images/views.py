"""Biblioteca de imagens no painel (RF-021)."""

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from app.mixins import PanelFormMixin, PanelViewMixin, SearchableListMixin

from .forms import MediaImageDetailsForm, MediaImageForm
from .models import MediaImage


class MediaImageListView(SearchableListMixin, PanelViewMixin, ListView):
    permission_required = 'images.view_mediaimage'
    model = MediaImage
    template_name = 'mediaimage_list.html'
    context_object_name = 'images'
    paginate_by = 24
    search_fields = ('alt_text', 'caption', 'credit')
    page_title = 'Imagens'

    def get_queryset(self):
        return super().get_queryset().select_related('uploaded_by')


class MediaImageDetailView(PanelViewMixin, DetailView):
    permission_required = 'images.view_mediaimage'
    model = MediaImage
    template_name = 'mediaimage_detail.html'
    context_object_name = 'image'
    page_title = 'Imagem'


class MediaImageCreateView(PanelFormMixin, CreateView):
    permission_required = 'images.add_mediaimage'
    model = MediaImage
    form_class = MediaImageForm
    template_name = 'mediaimage_create.html'
    success_url = reverse_lazy('image_list')
    success_message = 'Imagem enviada.'
    page_title = 'Enviar imagem'

    def form_valid(self, form):
        form.instance.uploaded_by = self.request.user
        return super().form_valid(form)


class MediaImageUpdateView(PanelFormMixin, UpdateView):
    permission_required = 'images.change_mediaimage'
    model = MediaImage
    form_class = MediaImageDetailsForm
    template_name = 'mediaimage_update.html'
    success_message = 'Imagem atualizada.'
    page_title = 'Editar imagem'

    def get_success_url(self):
        return reverse_lazy('image_detail', args=[self.object.pk])


class MediaImageDeleteView(PanelViewMixin, DeleteView):
    """Imagem em uso é protegida (seção 11 do PRD)."""

    permission_required = 'images.delete_mediaimage'
    model = MediaImage
    template_name = 'mediaimage_delete.html'
    context_object_name = 'image'
    success_url = reverse_lazy('image_list')
    page_title = 'Excluir imagem'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.is_in_use:
            messages.error(
                request,
                f'Esta imagem é usada em {self.object.usage_count} lugar'
                f'{"es" if self.object.usage_count > 1 else ""}. '
                'Troque a imagem nesses registros antes de excluí-la.',
            )
            return redirect('image_delete', pk=self.object.pk)
        messages.success(request, 'Imagem excluída.')
        return super().post(request, *args, **kwargs)
