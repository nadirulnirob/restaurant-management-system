from django.contrib import admin
from .models import Category, FoodItem, RestaurantTable, CartItem, Order, OrderItem, Payment

admin.site.register(Category)
@admin.register(FoodItem)
class FoodAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_available")
    list_filter = ("category", "is_available")
    search_fields = ("name",)
admin.site.register(RestaurantTable)
admin.site.register(CartItem)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "customer", "status", "total_amount", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("order_number", "customer__username")
    inlines = [OrderItemInline]
admin.site.register(Payment)
