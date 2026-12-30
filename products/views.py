from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Product

PER_PAGE_CHOICES = ('20', '50', '100')
SORT_CHOICES = {
    'price_asc': 'price',
    'price_desc': '-price',
    'name': 'name',
}


def product_list(request):
    sort = request.GET.get('sort', 'name')
    if sort not in SORT_CHOICES:
        sort = 'name'
    queryset = Product.objects.all().order_by(SORT_CHOICES[sort])

    per_page = request.GET.get('per_page', '20')
    if per_page not in PER_PAGE_CHOICES:
        per_page = '20'

    paginator = Paginator(queryset, int(per_page))
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'products/list.html', {
        'page': page,
        'sort': sort,
        'per_page': per_page,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'products/detail.html', {'product': product})
