from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Product, Order, OrderItem

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock')
    prepopulated_fields = {"slug": ("name",)}
    list_filter = ('category',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product', 'quantity', 'price')
    extra = 0

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'total_amount', 'paid', 'created_at')
    inlines = [OrderItemInline]
    readonly_fields = ('total_amount',)

admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)

