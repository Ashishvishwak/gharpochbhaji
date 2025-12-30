from django.urls import path
from . import views

urlpatterns = [
    path('add/<int:product_id>', views.add_cart, name='add_cart'),
    path('delete-cart/<int:product_id>/', views.delete_cart, name='delete_cart'),
    path('update_cart_item/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('customer_info', views.customer_info, name='customer_info'),
]