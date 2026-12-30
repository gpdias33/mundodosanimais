from django.contrib import admin

from .models import Marketplace


@admin.register(Marketplace)
class MarketplaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'link_mode', 'allows_price', 'is_active')
    list_filter = ('link_mode', 'allows_price', 'is_active')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
