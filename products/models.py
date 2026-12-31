from django.db import models


class Product(models.Model):
    name = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    price = models.DecimalField('Цена, ₽', max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField('Количество на складе', default=0)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    image = models.CharField('Изображение (static path)', max_length=255, blank=True, default='')
    images = models.JSONField('Галерея (список static path)', default=list, blank=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def in_stock(self):
        return self.stock > 0
