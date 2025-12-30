from django.urls import path
from shop import views

urlpatterns = [
    path('', views.index, name='index'),
    path('category/<slug:category_slug>/', views.store, name='product_by_category'),
]