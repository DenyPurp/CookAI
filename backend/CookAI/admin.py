from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'calories', 'protein', 'fat', 'carbs')
    list_filter = ('category',)
    search_fields = ('name',)

from .models import Product, InventoryItem

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'unit')
    list_filter = ('user', 'unit')