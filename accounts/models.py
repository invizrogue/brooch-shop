import uuid

from django.conf import settings
from django.db import models


class EmailVerification(models.Model):
    """Подтверждение электронной почты при регистрации."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='email_verification', verbose_name='Пользователь')
    email = models.EmailField('Электронная почта')
    token = models.UUIDField('Токен', default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    expires_at = models.DateTimeField('Ссылка действует до')
    is_confirmed = models.BooleanField('Подтверждено', default=False)

    class Meta:
        verbose_name = 'Подтверждение почты'
        verbose_name_plural = 'Подтверждения почты'

    def __str__(self):
        return f'{self.email} ({self.user.username})'
