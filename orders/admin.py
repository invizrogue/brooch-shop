from django.contrib import admin

from .models import Order, OrderItem


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('number', 'created_at', 'status', 'total', 'user')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('total',)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'name', 'price', 'quantity')
    search_fields = ('name',)
