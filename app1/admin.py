from django.contrib import admin

from .models import Cart, CartItem, Category, Contact, Items, Order


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'category_name')
    search_fields = ('category_name',)


@admin.register(Items)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'item_name', 'cat_name', 'price', 'stock', 'is_published')
    list_filter = ('cat_name', 'is_published')
    search_fields = ('item_name', 'cat_name__category_name')
    list_editable = ('price', 'stock', 'is_published')


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'updated_at', 'total_amount')
    search_fields = ('user__username', 'user__email')
    inlines = [CartItemInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity', 'subtotal')
    list_filter = ('product__cat_name',)
    search_fields = ('cart__user__username', 'product__item_name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'total_amount', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'created_at')
    search_fields = ('user__username', 'name', 'email', 'razorpay_order_id', 'razorpay_payment_id')


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('id', 'FName', 'Email', 'PhoneNumber')
    search_fields = ('FName', 'Email')
