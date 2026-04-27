from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
import json
import requests
import base64
from datetime import datetime
from decimal import Decimal

from .models import Product, Cart, CartItem, Order, OrderItem, Payment
from .utils import initiate_mpesa_payment, generate_order_number


# Authentication Views
def register(request):
    """User registration view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')

        if password != password_confirm:
            messages.error(request, 'Passwords do not match')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        # Create a cart for the user
        Cart.objects.create(user=user)
        messages.success(request, 'Registration successful! Please log in.')
        return redirect('login')

    return render(request, 'app/register.html')


def user_login(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('product-list')
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'app/login.html')


def user_logout(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')


# Product Views
def product_list(request):
    """Display all products"""
    products = Product.objects.all()
    return render(request, 'app/product_list.html', {'products': products})


def product_detail(request, pk):
    """Display product detail"""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'app/product_detail.html', {'product': product})


# Cart Views
@login_required(login_url='login')
def view_cart(request):
    """Display user's shopping cart"""
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.cartitem_set.all()
    total = cart.get_total()
    item_count = cart.get_item_count()

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total': total,
        'item_count': item_count,
    }
    return render(request, 'app/cart.html', context)


@login_required(login_url='login')
@require_POST
def add_to_cart(request):
    """Add product to cart (AJAX or form submission)"""
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 1))

    product = get_object_or_404(Product, pk=product_id)

    # Check stock
    if product.stock < quantity:
        messages.error(request, 'Not enough stock available')
        return redirect('product-detail', pk=product_id)

    # Get or create cart
    cart, created = Cart.objects.get_or_create(user=request.user)

    # Add or update cart item
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': quantity}
    )

    if not created:
        cart_item.quantity += quantity
        cart_item.save()

    messages.success(request, f'{product.name} added to cart!')
    return redirect('view-cart')


@login_required(login_url='login')
@require_POST
def remove_from_cart(request, pk):
    """Remove item from cart"""
    cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.success(request, f'{product_name} removed from cart')
    return redirect('view-cart')


@login_required(login_url='login')
@require_POST
def update_cart_item(request, pk):
    """Update quantity of item in cart"""
    cart_item = get_object_or_404(CartItem, pk=pk, cart__user=request.user)
    quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        cart_item.delete()
    else:
        if cart_item.product.stock < quantity:
            messages.error(request, 'Not enough stock available')
        else:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated')

    return redirect('view-cart')


# Checkout and Order Views
@login_required(login_url='login')
def checkout(request):
    """Checkout view - collect delivery info and initiate payment"""
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.cartitem_set.all()

    if not cart_items.exists():
        messages.error(request, 'Your cart is empty')
        return redirect('view-cart')

    if request.method == 'POST':
        phone_number = request.POST.get('phone_number')
        delivery_address = request.POST.get('delivery_address')

        # Validate phone number format (Kenya)
        if not phone_number.startswith('254') and not phone_number.startswith('0'):
            messages.error(request, 'Please enter a valid Kenyan phone number')
            return render(request, 'app/checkout.html', {'cart': cart, 'cart_items': cart_items})

        # Create order
        order_number = generate_order_number()
        order = Order.objects.create(
            user=request.user,
            order_number=order_number,
            phone_number=phone_number,
            delivery_address=delivery_address,
            total_amount=cart.get_total(),
        )

        # Create order items from cart items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

            # Reduce product stock
            item.product.stock -= item.quantity
            item.product.save()

        # Create payment record
        payment = Payment.objects.create(
            order=order,
            amount=order.total_amount,
            phone_number=phone_number,
        )

        # Clear cart
        cart_items.delete()

        # Redirect to payment page
        return redirect('initiate-payment', order_id=order.id)

    context = {
        'cart': cart,
        'cart_items': cart_items,
        'total': cart.get_total(),
    }
    return render(request, 'app/checkout.html', context)


# M-Pesa Payment Views
@login_required(login_url='login')
def initiate_payment(request, order_id):
    """Initiate M-Pesa payment"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = get_object_or_404(Payment, order=order)

    if request.method == 'POST':
        phone_number = request.POST.get('phone_number', order.phone_number)

        # Normalize phone number
        if phone_number.startswith('0'):
            phone_number = '254' + phone_number[1:]

        try:
            result = initiate_mpesa_payment(
                phone_number=phone_number,
                amount=int(order.total_amount),
                order_number=order.order_number,
            )

            if result.get('success'):
                payment.merchant_request_id = result.get('merchant_request_id')
                payment.checkout_request_id = result.get('checkout_request_id')
                payment.status = 'pending'
                payment.save()

                messages.success(request, 'Payment prompt sent to your phone. Please enter your M-Pesa PIN')
                return redirect('payment-pending', order_id=order.id)
            else:
                messages.error(request, f"Payment initiation failed: {result.get('error_message', 'Unknown error')}")
                return render(request, 'app/initiate_payment.html', {'order': order, 'payment': payment})

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return render(request, 'app/initiate_payment.html', {'order': order, 'payment': payment})

    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'app/initiate_payment.html', context)


@login_required(login_url='login')
def payment_pending(request, order_id):
    """Show payment pending status"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = get_object_or_404(Payment, order=order)

    context = {
        'order': order,
        'payment': payment,
    }
    return render(request, 'app/payment_pending.html', context)


def check_payment_status(request, order_id):
    """Check payment status (AJAX endpoint)"""
    try:
        order = Order.objects.get(id=order_id)
        payment = Payment.objects.get(order=order)

        return JsonResponse({
            'status': payment.status,
            'order_status': order.status,
            'receipt_number': payment.mpesa_receipt_number or '',
        })
    except (Order.DoesNotExist, Payment.DoesNotExist):
        return JsonResponse({'status': 'error'}, status=404)


@login_required(login_url='login')
def order_confirmation(request, order_id):
    """Display order confirmation"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    payment = get_object_or_404(Payment, order=order)
    order_items = order.items.all()

    context = {
        'order': order,
        'payment': payment,
        'order_items': order_items,
    }
    return render(request, 'app/order_confirmation.html', context)


# M-Pesa Callback
@csrf_exempt
@require_POST
def mpesa_callback(request):
    """Handle M-Pesa payment callback"""
    try:
        data = json.loads(request.body)
        result = data.get('Body', {}).get('stkCallback', {})

        checkout_request_id = result.get('CheckoutRequestID')
        result_code = result.get('ResultCode')
        result_desc = result.get('ResultDesc')

        # Find payment by checkout_request_id
        try:
            payment = Payment.objects.get(checkout_request_id=checkout_request_id)
        except Payment.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Payment not found'})

        if result_code == 0:
            # Payment successful
            callback_metadata = result.get('CallbackMetadata', {})
            items = callback_metadata.get('Item', [])

            # Extract payment details
            for item in items:
                if item.get('Name') == 'MpesaReceiptNumber':
                    payment.mpesa_receipt_number = item.get('Value')
                elif item.get('Name') == 'Amount':
                    payment.amount = Decimal(str(item.get('Value')))

            payment.status = 'completed'
            payment.save()

            # Update order status
            order = payment.order
            order.status = 'processing'
            order.save()

            return JsonResponse({'status': 'success', 'message': 'Payment received'})
        else:
            # Payment failed
            payment.status = 'failed'
            payment.save()

            order = payment.order
            order.status = 'cancelled'
            order.save()

            return JsonResponse({'status': 'success', 'message': f'Payment failed: {result_desc}'})

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})
