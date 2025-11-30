from django.contrib import admin
from .models import Product, Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['formatted_total_price']
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer_name', 'formatted_total_price', 'created_at']
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'formatted_total_price']
    inlines = [OrderItemInline]
    ordering = ['-created_at']
    search_fields = ['customer_name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'formatted_price', 'discount_percent', 'formatted_final_price', 'stock', 'image_tag']
    list_editable = ['discount_percent', 'stock']
    search_fields = ['name']
    readonly_fields = ['formatted_price', 'formatted_final_price', 'image_tag']