from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

from accounts import views as accounts_views
from cart import views as cart_views
from orders import views as order_views
from payments import views as payment_views
from products import views as product_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', product_views.product_list, name='product_list'),
    path('products/<int:pk>/', product_views.product_detail, name='product_detail'),
    path('cart/', cart_views.cart_list, name='cart_list'),
    path('cart/add/<int:product_id>/', cart_views.cart_add, name='cart_add'),
    path('cart/remove/<int:pk>/', cart_views.cart_remove, name='cart_remove'),
    path('orders/', order_views.order_history, name='order_history'),
    path('orders/new/', order_views.order_new, name='order_new'),
    path('orders/checkout/', order_views.checkout, name='checkout'),
    path('orders/<int:pk>/', order_views.order_detail, name='order_detail'),
    path('orders/<int:pk>/delivered/', order_views.mark_delivered, name='mark_delivered'),
    path('orders/<int:order_id>/pay/', payment_views.payment, name='payment'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('accounts/register/', accounts_views.register, name='register'),
    path('accounts/verify/<uuid:token>/', accounts_views.verify, name='verify'),
    path('accounts/resend/', accounts_views.resend, name='resend'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
