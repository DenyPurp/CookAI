from django.contrib import admin
from .models import Product, InventoryItem, Recipe


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'calories', 'protein', 'fat', 'carbs', 'is_vegetarian', 'is_vegan')
    list_filter = ('category', 'is_vegetarian', 'is_vegan')
    search_fields = ('name',)


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'unit')
    list_filter = ('user', 'unit')


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'source', 'is_favorite', 'reaction', 'created_at')
    list_filter = ('source', 'is_favorite', 'reaction')
    search_fields = ('title', 'user__username')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)