from django.db import models

from products.models import Product


class CartItem(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name='cart_items', verbose_name='Товар')
    user = models.ForeignKey(
        'auth.User', on_delete=models.CASCADE, related_name='cart_items', verbose_name='Пользователь')
    quantity = models.PositiveIntegerField('Количество', default=1)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Позиция корзины'
        verbose_name_plural = 'Позиции корзины'
        constraints = [
            models.UniqueConstraint(fields=['product', 'user'], name='uniq_cart_item'),
        ]

    def __str__(self):
        return f'{self.product.name} × {self.quantity}'

    @property
    def total(self):
        return self.product.price * self.quantity
