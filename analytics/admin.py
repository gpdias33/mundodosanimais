from django.contrib import admin

from .models import ArticleViewDaily


@admin.register(ArticleViewDaily)
class ArticleViewDailyAdmin(admin.ModelAdmin):
    list_display = ('article', 'date', 'count')
    list_filter = ('date',)
    search_fields = ('article__title',)
    readonly_fields = ('article', 'date', 'count')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
