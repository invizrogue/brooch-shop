from decimal import Decimal

from django.db import models

from products.models import Product


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидает оплаты'
        PAID = 'paid', 'Оплачен'
        DELIVERED = 'delivered', 'Доставлен'
        CANCELLED = 'cancelled', 'Отменён'

    user = models.ForeignKey(
        'auth.User', on_delete=models.CASCADE, related_name='orders', verbose_name='Пользователь')
    status = models.CharField('Статус', max_length=16, choices=Status.choices, default=Status.PENDING)
    total = models.DecimalField('Сумма, ₽', max_digits=10, decimal_places=2, default=Decimal('0.00'))
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return self.number

    @property
    def number(self):
        return f'#{self.pk:05d}'


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name='items', verbose_name='Заказ')
    product = models.ForeignKey(
        Product, on_delete=models.SET_NULL, null=True, related_name='order_items', verbose_name='Товар')
    name = models.CharField('Название', max_length=200)
    price = models.DecimalField('Цена, ₽', max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField('Количество', default=1)

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f'{self.name} × {self.quantity}'

    @property
    def total(self):
        return self.price * self.quantity
