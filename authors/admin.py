from django.contrib import admin

from .models import Author


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'credentials', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'credentials')
    prepopulated_fields = {'slug': ('name',)}
