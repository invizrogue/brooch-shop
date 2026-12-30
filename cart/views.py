from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Product

from .models import CartItem


def _parse_quantity(value, default=1, cap=999):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return max(1, min(number, cap))


@login_required
def cart_list(request):
    items = list(CartItem.objects.filter(user=request.user)
                 .select_related('product').order_by('product__name'))
    return render(request, 'cart/cart.html', {
        'items': items,
        'count': sum(item.quantity for item in items),
        'total': sum(item.total for item in items),
    })


@login_required
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    if request.method == 'POST':
        quantity = _parse_quantity(request.POST.get('quantity'))
        if product.stock <= 0:
            messages.error(request, f'«{product.name}» сейчас нет в наличии.')
        else:
            item, created = CartItem.objects.get_or_create(
                product=product, user=request.user,
                defaults={'quantity': quantity})
            if not created:
                item.quantity += quantity
            item.quantity = min(item.quantity, product.stock)
            item.save(update_fields=['quantity', 'updated_at'])
            messages.success(request, 'Товар добавлен в корзину.')
    return redirect('cart_list')


@login_required
def cart_remove(request, pk):
    if request.method == 'POST':
        CartItem.objects.filter(pk=pk, user=request.user).delete()
        messages.success(request, 'Товар убран из корзины.')
    return redirect('cart_list')
