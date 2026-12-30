from django.contrib import admin

from .models import ArticleProduct, Product


class ArticleProductInline(admin.TabularInline):
    model = ArticleProduct
    extra = 0
    autocomplete_fields = ('article',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'marketplace', 'is_active', 'price', 'price_checked_at')
    list_filter = ('is_active', 'marketplace')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ArticleProductInline]
