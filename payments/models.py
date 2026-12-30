from django.db import models

from orders.models import Order


class Payment(models.Model):
    order = models.OneToOneField(
        Order, on_delete=models.CASCADE, related_name='payment', verbose_name='Заказ')
    method = models.CharField(max_length=16, default='card', verbose_name='Способ оплаты')
    amount = models.DecimalField('Сумма, ₽', max_digits=10, decimal_places=2)
    created_at = models.DateTimeField('Оплачен', auto_now_add=True)

    class Meta:
        verbose_name = 'Оплата'
        verbose_name_plural = 'Оплаты'

    def __str__(self):
        return f'Оплата заказа {self.order.number}: {self.amount} ₽'
