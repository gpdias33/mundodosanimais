from django.contrib import admin

from .models import Page, SiteSetting


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_published', 'show_in_footer', 'order')
    list_filter = ('is_published', 'show_in_footer')
    search_fields = ('title',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'contact_email', 'updated_at')

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
