from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from orders.models import Order

from .models import Payment


@login_required
def payment(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related('payment').prefetch_related('items'),
        pk=order_id, user=request.user)
    if order.status != Order.Status.PENDING:
        return redirect('order_detail', pk=order.pk)
    if request.method == 'POST':
        with transaction.atomic():
            fresh = Order.objects.select_for_update().get(pk=order.pk)
            if fresh.status == Order.Status.PENDING:
                Payment.objects.create(order=fresh, amount=fresh.total)
                fresh.status = Order.Status.PAID
                fresh.save(update_fields=['status'])
        messages.success(request, f'Оплата заказа {order.number} прошла успешно.')
        return redirect('order_detail', pk=order.pk)
    return render(request, 'payments/payment.html', {'order': order})
