import json
from django.shortcuts import get_object_or_404, render,redirect
from shop.models import Product
from .models import Cart,CartItem,CustomerInfo
from django.contrib import messages

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import EmailMessage
from django.conf import settings
# Create your views here.


def _get_cart(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart(request, product_id):
    product = Product.objects.get(id = product_id)
    try:
        cart = Cart.objects.get(cart_id = _get_cart(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(
            cart_id = _get_cart(request)
        )
    cart.save()

    try:
        cart_item = CartItem.objects.get(product=product, cart=cart)
        cart_item.quantity += product.display_weight
        cart_item.save()
    except CartItem.DoesNotExist:
        cart_item = CartItem.objects.create(
            product = product,
            quantity = product.display_weight,
            cart = cart,
        )
    cart = cart_item.cart
    total = 0
    total_items_in_g = 0
    total_items_in_quantity = 0

    for item in cart.cartitem_set.all():
        if item.product.is_quantity:
            total += item.quantity * item.product.price
            total_items_in_quantity += item.quantity
            
        else:
            total += (item.quantity * item.product.price) / item.product.display_weight
            total_items_in_g += item.quantity
    
    cart_items = [
        {
            'product': {
                'id': item.product.id,
                'name': item.product.name,
                'price': item.product.price,
                'weight': item.product.weight,
                'display_weight': item.product.display_weight,
                'primary_image': item.product.primary_image.url
            },
            'quantity': item.quantity,
            'is_quantity': item.product.is_quantity,
            'cart_id':item.id
        }
        for item in cart.cartitem_set.all()
    ]
    total_products = cart.cartitem_set.count()        

    return JsonResponse({
        'success': True,
        'total': total,
        'cart_items': cart_items,
        'total_items_in_g':total_items_in_g,
        'total_items_in_quantity':total_items_in_quantity,
        'total_products':total_products

    })
@require_POST
def update_cart_item(request, item_id):
    print("+-")
    data = json.loads(request.body)
    quantity = float(data.get('quantity'))  # Ensure it's a float
    print(quantity)
    try:
        cart_item = CartItem.objects.get(id=item_id)
        if quantity == 0:
            cart_item.delete()
            action='delete'
        else:
            cart_item.quantity = quantity
            cart_item.save()
            action='save'

        product1 = Product.objects.get(id=cart_item.product_id)
        single_total_product_price = product1.price * cart_item.quantity
        weight=product1.weight
        display_weight=product1.display_weight
        print("weight")
        print(weight)
        # Recalculate totals after updating the quantity
        cart = cart_item.cart
        total = 0
        total_items_in_g = 0
        total_items_in_quantity = 0

        for item in cart.cartitem_set.all():
            if item.product.is_quantity:
                total += item.quantity * item.product.price
                total_items_in_quantity += item.quantity
                
            else:
                total += (item.quantity * item.product.price) / item.product.display_weight
                total_items_in_g += item.quantity
        print(total_items_in_g)
        print(total_items_in_quantity)
        total_products = cart.cartitem_set.count()
        new_quantity = cart_item.quantity
        print("new_quantity")
        print(new_quantity)
        
        cart_items = [
        {
            'product': {
                'id': item.product.id,
                'name': item.product.name,
                'price': item.product.price,
                'weight': item.product.weight,
                'display_weight': item.product.display_weight,
                'primary_image': item.product.primary_image.url
            },
            'quantity': item.quantity,
            'is_quantity': item.product.is_quantity,
            'cart_id':item.id
        }
        for item in cart.cartitem_set.all()
    ]
        return JsonResponse({
            'cart_items': cart_items,
            'total': total,
            'action':action,
            'new_quantity':new_quantity,
            'total_products': total_products,
            'total_items_in_quantity': total_items_in_quantity,
            'total_items_in_g': total_items_in_g,
            'single_total_product_price':single_total_product_price,
            'productId': cart_item.product_id ,
            'item_total_price': cart_item.product.price * cart_item.quantity if cart_item.product.is_quantity else (cart_item.quantity * cart_item.product.price) / 1000 ,
            'item_weight':weight,  
            'display_weight':display_weight
        })
    except CartItem.DoesNotExist:
        return JsonResponse({'error': 'Cart item not found'}, status=404)
    
# def delete_cart(request, product_id):
#     print("delete")
#     cart = Cart.objects.get(cart_id=_get_cart(request))
#     product = get_object_or_404(Product, id=product_id)
#     cart_item = CartItem.objects.get(cart__cart_id=cart, product=product)
#     cart_item.delete()
#     messages.error(request, 'Product successfully removed to your cart')
#     # cart_item.save()

#     return redirect('index')

def delete_cart(request, product_id):
    print(product_id)
    if request.method == 'POST':
        cart = Cart.objects.get(cart_id=_get_cart(request))
        product = get_object_or_404(Product, id=product_id)
        cart_item = CartItem.objects.get(cart__cart_id=cart, product=product)
        cart_item.delete()
        total = 0
        total_items_in_g = 0
        total_items_in_quantity = 0
        total_products = 0
        total_products = CartItem.objects.filter(cart=cart).count()
        
        cart_items = CartItem.objects.filter(cart__cart_id=cart)
        for item in cart_items:
            if item.product.is_quantity:
                total += item.quantity * item.product.price
                total_items_in_quantity += item.quantity
            else:
                total += (item.quantity * item.product.price) / 1000
                total_items_in_g += item.quantity

        print(total_products)    
        print(total_items_in_quantity)  
        print(total_items_in_g)  
        print(total)    
        cart_items = [
        {
            'product': {
                'id': item.product.id,
                'name': item.product.name,
                'price': item.product.price,
                'weight': item.product.weight,
                'display_weight': item.product.display_weight,
                'primary_image': item.product.primary_image.url,
            },
            'quantity': item.quantity,
            'is_quantity': item.product.is_quantity,
            'cart_id':item.id
        }
        for item in cart.cartitem_set.all()
    ]
        response_data = {
            'success': True,
            'status': 'success',
            'cart_items':cart_items,
            'message': 'Item removed successfully',
            'total': total,
            'total_items_in_quantity': total_items_in_quantity,
            'total_items_in_g': total_items_in_g,
            'total_products': total_products,
        }
        return JsonResponse(response_data)
       
def customer_info(request):
    cart = Cart.objects.get(cart_id=_get_cart(request))
    customer, created = CustomerInfo.objects.get_or_create(cart=cart)

    if request.method == 'POST':
        customer.name = request.POST['name']
        customer.contact_number = request.POST['contactnumber']
        customer.address = request.POST['address']
        customer.save()

        # Calculate totals and gather cart items
        total = 0
        total_items_in_g = 0
        total_items_in_quantity = 0
        cart_items_list = []

        for item in cart.cartitem_set.all():
            if item.product.is_quantity:
                total += item.quantity * item.product.price
                total_items_in_quantity += item.quantity
                display = f"{item.quantity} Quantity"
            else:
                total += (item.quantity * item.product.price) / item.product.display_weight
                total_items_in_g += item.quantity
                if item.quantity < 1000:
                    display = f"{item.quantity} g"
                else:
                    display = f"{item.quantity / 1000:.3f} kg"

            cart_items_list.append(f"{item.product.name} - {display}")

            total_products = cart.cartitem_set.count()

        # Create the email message content
        email_message_content = (
            f"Hello You Got New Order.\n\n"
            f"Name: {customer.name}\n"
            f"Contact Number: {customer.contact_number}\n"
            f"Address: {customer.address}\n\n"
            f"Cart Items:\n" + "\n".join(cart_items_list) + "\n\n"
            f"Total: {total}\n"
            f"Total Items in Quantity: {total_items_in_quantity}\n"
            f"Total Items in Grams: {total_items_in_g}\n"
            f"Total Products: {total_products}\n"
        )

        # Send the email
        email_message = EmailMessage(
            "New Order Received",
            email_message_content,
            settings.EMAIL_HOST_USER,
            ["prajwalwarkhade2862000@gmail.com"],  # You can replace this with the actual recipient email
        )

        email_message.send()

        return redirect('index')

    context = {}
    return render(request, 'index.html', context)