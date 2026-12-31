from django.db.models import Sum

from .models import CartItem


def cart_count(request):
    """Количество товаров в корзине пользователя — для бейджа в меню."""
    if request.user.is_authenticated:
        agg = CartItem.objects.filter(user=request.user).aggregate(total=Sum('quantity'))
        return {'cart_item_count': agg['total'] or 0}
    return {'cart_item_count': 0}
