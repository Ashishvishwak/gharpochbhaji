from django.contrib import admin
from .models import Product,Category
# Register your models here.

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name','price','weight','is_available')
    prepopulated_fields ={'slug':('name',)}

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    prepopulated_fields ={'category_slug':('name',)}

admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)