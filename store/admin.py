from django.contrib import admin
from .models import Favorite, UserProfile, Checkout, ProductCategory

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'phone', 'points', 'city']
    list_filter = ['gender', 'city']
    search_fields = ['user__username', 'user__email', 'phone']
    readonly_fields = ['points']
    fields = ['user', 'phone', 'gender', 'birthdate', 'address', 'city', 'avatar', 'points', 'cart_data']

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product_id', 'name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'name']
    readonly_fields = ['created_at']

@admin.register(Checkout)
class CheckoutAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product_name', 'total_price', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'product_name']
    readonly_fields = ['created_at']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'api_name', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'api_name']