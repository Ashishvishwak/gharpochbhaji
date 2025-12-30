from django.shortcuts import render, get_list_or_404
from .models import Product, Category
from cart.views import _get_cart
from cart.models import *

def index(request):
    categories = Category.objects.all()
    cart = _get_cart(request)
    cart_items = CartItem.objects.filter(cart__cart_id=cart)
    cart_product_ids = cart_items.values_list('product_id', flat=True)


    category_product_map = {
        category: Product.objects.filter(category=category, is_available=True)
        for category in categories
    }

    cart = _get_cart(request)
    total = 0
    total_items_in_g = 0
    total_items_in_quantity = 0
    total_products = 0
    try:
        cart_items = CartItem.objects.filter(cart__cart_id=cart)
        total_products = cart_items.count()
        for item in cart_items:
            if item.product.is_quantity:
                total += item.quantity * item.product.price
                total_items_in_quantity += item.quantity
            else:
                total += (item.quantity * item.product.price) / 1000
                total_items_in_g += item.quantity
    except CartItem.DoesNotExist:
        cart_items = None
   
    context = {
        'category_product_map': category_product_map,
        'cart_items': cart_items,
        'total': total,
        'total_items_in_quantity': total_items_in_quantity,
        'total_items_in_g': total_items_in_g,
        'total_products': total_products,
        'categories': categories,
        'cart_product_ids': cart_product_ids,
       
    }
    return render(request, 'index.html', context)

def store(request, category_slug=None):
    categories = Category.objects.all().order_by('-id')
    products = None

    if category_slug:
        category = get_list_or_404(Category, category_slug=category_slug)
        products = Product.objects.filter(category=category[0].id, is_available=True).order_by('-id')
    else:
        products = Product.objects.filter(is_available=True).order_by('-id')

    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'index.html', context)