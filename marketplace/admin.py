from django.contrib import admin
from .models import Product, Service


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'is_available', 'is_featured', 'updated_at')
    list_filter = ('category', 'is_available', 'is_featured')
    search_fields = ('name', 'description')
    list_editable = ('is_available', 'is_featured')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Product details', {'fields': ('name', 'category', 'description', 'price', 'image')}),
        ('Store display', {'fields': ('is_available', 'is_featured')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active', 'display_order', 'updated_at')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    list_editable = ('is_active', 'display_order')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Service details', {'fields': ('name', 'category', 'description', 'image')}),
        ('Store display', {'fields': ('is_active', 'display_order')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
