from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from cart.models import CartItem
from products.models import Product

from .models import Order, OrderItem


def _parse_quantity(value, default=1, cap=999):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(1, min(number, cap))


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items__product')
    return render(request, 'orders/history.html', {
        'orders': orders,
    })


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('payment').prefetch_related('items'),
        pk=pk, user=request.user)
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def order_new(request):
    """Быстрый заказ одного товара (только если он есть в наличии)."""
    if request.method != 'POST':
        return redirect('product_list')
    raw_id = request.POST.get('product_id')
    product = Product.objects.filter(pk__exact=raw_id).first() if raw_id and str(raw_id).isdigit() else None
    if product is None:
        messages.error(request, 'Выберите товар для заказа.')
        return redirect('product_list')
    quantity = _parse_quantity(request.POST.get('quantity'))

    order = None
    with transaction.atomic():
        fresh = Product.objects.select_for_update().get(pk=product.pk)
        if fresh.stock >= quantity:
            order = Order.objects.create(user=request.user, total=fresh.price * quantity)
            OrderItem.objects.create(
                order=order, product=fresh, name=fresh.name, price=fresh.price, quantity=quantity)
            fresh.stock -= quantity
            fresh.save(update_fields=['stock'])

    if order is None:
        messages.error(request, f'Недостаточно товаров на складе: «{product.name}» (доступно {product.stock} шт.).')
        return redirect('product_detail', pk=product.pk)
    messages.success(request, f'Заказ {order.number} оформлен — перейдите к оплате.')
    return redirect('payment', order_id=order.pk)


@login_required
@require_POST
def checkout(request):
    """Оформляет заказ из корзины, проверяя наличие каждого товара."""
    items = list(CartItem.objects.filter(user=request.user).select_related('product'))
    if not items:
        messages.error(request, 'Корзина пуста.')
        return redirect('cart_list')

    order = None
    with transaction.atomic():
        locked = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=[i.product_id for i in items])}
        if all(locked.get(i.product_id) and locked[i.product_id].stock >= i.quantity for i in items):
            total = sum(locked[i.product_id].price * i.quantity for i in items)
            order = Order.objects.create(user=request.user, total=total)
            for item in items:
                product = locked[item.product_id]
                OrderItem.objects.create(
                    order=order, product=product, name=product.name, price=product.price, quantity=item.quantity)
                product.stock -= item.quantity
                product.save(update_fields=['stock'])
            CartItem.objects.filter(user=request.user).delete()

    if order is None:
        messages.error(request, 'Недостаточно товаров на складе — проверьте состав корзины.')
        return redirect('cart_list')
    messages.success(request, f'Заказ {order.number} оформлен — перейдите к оплате.')
    return redirect('payment', order_id=order.pk)


@login_required
@require_POST
def mark_delivered(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status == Order.Status.PAID:
        order.status = Order.Status.DELIVERED
        order.save(update_fields=['status'])
        messages.success(request, f'Заказ {order.number} отмечен доставленным.')
    return redirect('order_detail', pk=pk)
