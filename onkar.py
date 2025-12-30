    <!-- Home Section  -->
    <section id="mainSection"
        class="px-[20px] xl:px-[78px] pt-[170px] lg:pt-[100px] md:pt-[100px] flex items-start flex-col gap-[20px] relative top-[0px] lg:top-[70px]">
        <div class="hidden md:block w-[100%] h-auto bg-[#f4f4f4] rounded-[30px]">
            <img src="/static/images/deskframe.png" alt="" class="w-[100%] object-cover">
        </div>
        <div class="md:hidden w-[100%] h-auto bg-[#f4f4f4] rounded-[30px]">
            <img src="/static/images/mobframe.png" alt="" class="w-[100%] object-cover">
        </div>
        <!-- Whats in your mind ? -->
        <div class="w-full">
    {% for category, products in category_product_map.items %}
    <h1 class="text-[20px] font-medium text-green-800 underline underline-offset-2 py-[20px] sora">{{ category.name }}</h1>
    <!-- NotFound Msg -->
    <div id="notFound" class="w-full flex items-center justify-center {% if products %}hidden{% endif %}">
        <h1 class="text-center text-[20px] font-medium sora underline underline-offset-2">Sorry, We don't have this product<br> but we will add this and let you know</h1>
    </div>
    <!-- Products -->
    <div class="grid gap-[20px] grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6">
        <!-- Product Template -->
        {% for product in products %}
        <div class="group product-card flex items-start gap-2 flex-col p-3 rounded-[25px] border cursor-pointer transition duration-[0.2s]">
            <div class="w-full aspect-w-1 aspect-h-1 flex items-center justify-center rounded-2xl bg-white overflow-hidden">
                <img src="{{ product.primary_image.url }}" alt="Product Image" class="object-cover w-full h-full scale-100 group-hover:scale-110 transition duration-[0.3s]">
            </div>
            <p class="productName w-full truncate pt-1">{{ product.name }}</p>
            <div class="w-full"></div>
            <div class="flex items-center w-full justify-between gap-2">
                <p id="gram" class="text-[14px] px-[10px] py-1 bg-gray-200 w-1/2 flex items-center justify-center rounded-full font-medium">
                    {{ product.weight }} {% if product.is_quantity %}Piece{% else %} g{% endif %}
                </p>
                <p id="price" class="text-[16px] px-5 py-1 bg-gray-200 w-1/2 flex items-center justify-center rounded-full font-medium text-green-700">
                    ₹{{ product.price }}
                </p>
            </div>
            <a class="addToCart w-full" href="#" data-product-id="{{ product.id }}">
                <button class="w-full flex items-center justify-center rounded-full px-5 py-2 transition duration-[0.3s] {% if product.id in cart_product_ids %}bg-[#34A853] text-white{% else %}bg-gray-200 text-[#5f5f5f]{% endif %} font-semibold mt-1">
                    {% if product.id in cart_product_ids %}Added to Cart{% else %}Add to Cart{% endif %}
                </button>
            </a>
        </div>
        {% endfor %}
        <!-- End of Product Template -->
    </div>
    {% endfor %}
</div>


<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
$(document).ready(function() {
            $('.addToCart').on('click', function(e) {
                e.preventDefault();
                var $button = $(this).find('button');
                var productId = $(this).data('product-id');
                $.ajax({
                    url: '/add/' + productId,
                    method: 'POST',
                    data: {
                        'csrfmiddlewaretoken': '{{ csrf_token }}'
                    },
                    success: function(response) {
                        if (response.product_id) {
                            $button.removeClass('bg-gray-200 text-[#5f5f5f]').addClass('bg-[#34A853] text-white');
                            $button.text('Added to Cart');
                            location.reload()
                        }
                    }
                });
            });
        });


from django.shortcuts import render, get_list_or_404
from .models import Product, Category
from cart.views import _get_cart
from cart.models import *

def index(request):
    categories = Category.objects.all().order_by('-id')
    cart = _get_cart(request)
    cart_items = CartItem.objects.filter(cart__cart_id=cart)
    cart_product_ids = cart_items.values_list('product_id', flat=True)

    category_product_map = {
        category: Product.objects.filter(category=category, is_available=True).order_by('-id')
        for category in categories
    }

    cart = _get_cart(request)
    total = 0
    total_items = 0
    total_products = 0
    try:
        cart_items = CartItem.objects.filter(cart__cart_id=cart)
        total_products = cart_items.count()
        for item in cart_items:
            if item.product.is_quantity:
                total += item.quantity * item.product.price
            else:
                total += (item.quantity * item.product.price) / 1000
            total_items += item.quantity
    except CartItem.DoesNotExist:
        cart_items = None

    context = {
        'category_product_map': category_product_map,
        'cart_items': cart_items,
        'total': total,
        'total_items': total_items,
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

import json
from django.shortcuts import get_object_or_404, render, redirect
from shop.models import Product
from .models import Cart, CartItem
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

# Helper function to get or create the cart
def _get_cart(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

@csrf_exempt
def add_cart(request, product_id):
    product = Product.objects.get(id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_get_cart(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            cart_id=_get_cart(request)
        )
    cart.save()

    try:
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.quantity += product.weight
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(
            product=product,
            quantity=product.weight,
            cart=cart,
        )
    cart_item.save()

    # Calculate totals
    total = sum(item.quantity * item.product.price for item in cart.cartitem_set.all())
    total_items = sum(item.quantity for item in cart.cartitem_set.all())
    total_products = cart.cartitem_set.count()

    # Check if the request is AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'product_id': product.id})
    
    messages.success(request, 'Product successfully added to your cart')
    return redirect('index')

@require_POST
def update_cart_item(request, item_id):
    data = json.loads(request.body)
    quantity = float(data.get('quantity'))  # Ensure it's a float

    try:
        cart_item = CartItem.objects.get(id=item_id)
        cart_item.quantity = quantity
        cart_item.save()

        # Recalculate totals after updating the quantity
        cart = cart_item.cart
        total = 0
        total_items = 0

        for item in cart.cartitem_set.all():
            if item.product.is_quantity:
                total += item.quantity * item.product.price
            else:
                total += (item.quantity * item.product.price) / 1000
            total_items += item.quantity
        print(total)
        total_products = cart.cartitem_set.count()

        return JsonResponse({
            'total': total,
            'total_products': total_products,
            'total_items': total_items,
            'item_total_price': cart_item.product.price * cart_item.quantity if cart_item.product.is_quantity else (cart_item.quantity * cart_item.product.price) / 1000
        })
    except CartItem.DoesNotExist:
        return JsonResponse({'error': 'Cart item not found'}, status=404)
    
def delete_cart(request, product_id):
    cart = Cart.objects.get(cart_id=_get_cart(request))
    product = get_object_or_404(Product, id=product_id)
    cart_item = CartItem.objects.get(cart__cart_id=cart, product=product)
    cart_item.delete()
    messages.error(request, 'Product successfully removed from your cart')

    return redirect('index')


    # document.querySelectorAll('.change-quantity').forEach(button => {
    #         button.addEventListener('click', function(event) {
    #             const action = event.target.getAttribute('data-action');
    #             const form = event.target.closest('form');
    #             const quantityInput = form.querySelector('.quantity');
    #             const quantityDisplay = form.querySelector('.quantity-display');
    #             const currentQuantity = parseInt(quantityInput.value);
    #             const isQuantity = quantityInput.getAttribute('data-is-quantity') === 'true';
    #             let newQuantity = currentQuantity;
        
    #             if (action === 'decrease' && currentQuantity > 1) {
    #                 newQuantity--;
    #             } else if (action === 'increase') {
    #                 newQuantity++;
    #             }
        
    #             quantityInput.value = newQuantity;
    #             quantityDisplay.innerText = newQuantity;
        
    #             updateCart(form);
    #         });
    #     });


    # $(document).ready(function () {

    #         $('.removeFromCart').on('click', function (e) {
    #             e.preventDefault();
    #             var productId = $(this).data('product-id');
    #             var productElement = $(this).closest('.productCard'); // Adjust selector based on your HTML structure

    #             $.ajax({
    #                 url: '{% url "delete_cart" 0 %}'.replace('0', productId),
    #                 method: 'GET', // Change to 'POST' if your view expects a POST request
    #                 success: function (response) {
    #                     location.reload()
    #                     // Remove the product element from the DOM
    #                     productElement.remove();

    #                     // Optionally, update the cart HTML directly
    #                     // $('#cart').html(response.cart_html);

    #                     // Display success message


    #                     // Reopen the cart to maintain its state

    #                 },
    #                 error: function (xhr, errmsg, err) {
    #                     // Handle errors here
    #                     console.log(xhr.status + ": " + xhr.responseText);
    #                 }
    #             });
    #         });


    #     });








# document.addEventListener('DOMContentLoaded', () => {
#             // Restore scroll position
#             const scrollPosition = sessionStorage.getItem('scrollPosition');
#             if (scrollPosition !== null) {
#                 window.scrollTo(0, parseInt(scrollPosition, 10));
#                 sessionStorage.removeItem('scrollPosition');
#             }
#             console.log("add to cart")
        
#             // Handle Add to Cart button click
#             document.querySelectorAll('.addToCart').forEach(link => {
#                 link.addEventListener('click', function(e) {
#                     e.preventDefault();
#                     const productId = this.dataset.productId;
#                     const button = this.querySelector('button');
        
#                     fetch(`{% url "add_cart" 0 %}`.replace('0', productId), {
#                         method: 'GET',
#                         headers: {
#                             'Content-Type': 'application/json',
#                             'X-CSRFToken': getCsrfToken() // Adjust based on your CSRF handling
#                         }
#                     })
#                     .then(response => response.json())
#                     .then(data => {
                        
#                         if (data.success) {
#                             console.log("success")
#                             button.textContent = 'Added to Cart';
#                             button.classList.remove('bg-gray-200', 'text-[#5f5f5f]');
#                             button.classList.add('bg-[#34A853]', 'text-white');
#                             const cartMoneyCount = document.querySelector('#cartMoneyCount');
#                             if (cartMoneyCount) {
#                                 cartMoneyCount.innerHTML = `<p class="font-medium text-white total-amount">₹${data.total}</p>`;
#                             }
#                         } else {
#                             console("error")
#                             console.error('Error:', data.error);
#                         }
#                     })
#                     .catch(error => {
#                         console.error('Error:', error);
#                     });
#                 });
#             });




# $(document).ready(function () {
#             // Restore scroll position
#             let scrollPosition = sessionStorage.getItem('scrollPosition');
#             if (scrollPosition !== null) {
#                 $(window).scrollTop(scrollPosition);
#                 sessionStorage.removeItem('scrollPosition');
#             }
        
#             // Your existing code...
#             $('.addToCart').on('click', function (e) {
#                     e.preventDefault();
#                 var productId = $(this).data('product-id');
#                 var button = $(this).find('button');
        
#                 $.ajax({
#                     url: '{% url "add_cart" 0 %}'.replace('0', productId),
#                         method: 'GET',
#                     success: function (response) {
#                         button.text('Added to Cart');
#                         button.removeClass('bg-gray-200 text-[#5f5f5f]');
#                         button.addClass('bg-[#34A853] text-white');
                        
#                         // Save scroll position before reloading
#                         sessionStorage.setItem('scrollPosition', $(window).scrollTop());
        
#                         window.location.reload(true);
#                     },
#                     error: function (xhr, errmsg, err) {
#                         console.log(xhr.status + ": " + xhr.responseText);
#                     }
#                     });
        
#             });


#  $('#closeAlert').on('click', function () {
#                 $('#alert').hide();
#                 });
#             });
        
