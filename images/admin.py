from django.contrib import admin

from .models import MediaImage


@admin.register(MediaImage)
class MediaImageAdmin(admin.ModelAdmin):
    list_display = ('alt_text', 'width', 'height', 'uploaded_by', 'created_at')
    search_fields = ('alt_text', 'caption', 'credit')
    readonly_fields = ('width', 'height', 'variants')
