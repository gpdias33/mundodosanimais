"""O artigo é trabalhado no painel; o Django Admin serve para consulta e apoio."""

from django.contrib import admin

from .models import Article, ArticleEvent, ArticleSource


class ArticleSourceInline(admin.TabularInline):
    model = ArticleSource
    extra = 0


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'category', 'author', 'publish_at', 'is_featured')
    list_filter = ('status', 'is_featured', 'is_sensitive', 'category')
    search_fields = ('title', 'summary')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('category', 'author', 'cover', 'tags')
    filter_horizontal = ('related',)
    readonly_fields = ('search_title', 'search_text', 'created_at', 'updated_at')
    inlines = [ArticleSourceInline]


@admin.register(ArticleEvent)
class ArticleEventAdmin(admin.ModelAdmin):
    """Só leitura: a tabela é de inclusão (RF-024)."""

    list_display = ('article', 'user', 'from_status', 'to_status', 'created_at')
    list_filter = ('to_status',)
    search_fields = ('article__title',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
