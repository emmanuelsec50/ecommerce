from django.urls import path
from . import views

urlpatterns = [
    # Auth URLs
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Product URLs
    path('', views.product_list, name='product-list'),
    path('product/<int:pk>/', views.product_detail, name='product-detail'),

    # Cart URLs
    path('cart/', views.view_cart, name='view-cart'),
    path('cart/add/', views.add_to_cart, name='add-to-cart'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove-from-cart'),
    path('cart/update/<int:pk>/', views.update_cart_item, name='update-cart-item'),

    # Checkout and Order URLs
    path('checkout/', views.checkout, name='checkout'),
    path('order/<int:order_id>/confirmation/', views.order_confirmation, name='order-confirmation'),

    # Payment URLs
    path('order/<int:order_id>/payment/initiate/', views.initiate_payment, name='initiate-payment'),
    path('order/<int:order_id>/payment/pending/', views.payment_pending, name='payment-pending'),
    path('api/payment/status/<int:order_id>/', views.check_payment_status, name='check-payment-status'),
    path('api/payment/callback/', views.mpesa_callback, name='mpesa-callback'),
]
