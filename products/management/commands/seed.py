import random

from django.core.management.base import BaseCommand

from products.models import Product

BASE_NAMES = [
    'Ромашка', 'Ласточка', 'Журавль', 'Подсолнух', 'Звезда', 'Луна', 'Сердце', 'Бабочка',
    'Гранат', 'Калина', 'Веточка', 'Королева', 'Павлин', 'Медведь', 'Рыбка', 'Колокольчик',
    'Виноград', 'Яблоко', 'Черёмуха', 'Берёзка', 'Ивушка', 'Роза', 'Тюльпан', 'Лотос',
    'Кактус', 'Ежик', 'Зайка', 'Мышонок', 'Совёнок', 'Ёлочка', 'Снежинка', 'Солнышко',
    'Облачко', 'Радуга', 'Комета', 'Шестерёнка', 'Ключ', 'Компас', 'Перо', 'Фонарик',
    'Гирлянда', 'Корона', 'Бусы', 'Овёс', 'Мир', 'Полёт', 'Мечта', 'Улыбка', 'Гармония',
]
STYLES = [
    'ручная работа', 'латунь с позолотой', 'стеклянная вставка', 'эмалевая роспись',
    'закристаллизованная поверхность', 'серебро 925 пробы', 'керамика и латунь', 'массив яшмы',
]
PRICES = [199, 299, 399, 499, 590, 790, 990, 1290, 1590, 1990, 2490, 2990, 3490, 3990, 4990]


class Command(BaseCommand):
    help = 'Заполняет каталог демо-брошками'

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=48, help='сколько товаров создать')
        parser.add_argument('--if-empty', action='store_true', help='создавать только если каталог пуст')

    def handle(self, *args, **options):
        count = max(1, options['count'])
        if options['if_empty'] and Product.objects.exists():
            self.stdout.write('Каталог уже заполнен — пропуск.')
            return
        rng = random.Random(20261230)
        names = BASE_NAMES + [f'Коллекция {i:02d}' for i in range(1, 500)]
        products = []
        for index, raw in enumerate(names[:count]):
            name = f'Брошка «{raw}»'
            products.append(Product(
                name=name,
                description=(
                    f'{STYLES[index % len(STYLES)].capitalize()}. Элегантная брошка, которая '
                    f'оживит пальто, пиджак или сумку. Надёжное штыфтовое крепление, '
                    f'сплав без никеля, гипоаллергенное покрытие.'
                ),
                price=PRICES[rng.randrange(len(PRICES))],
                stock=rng.choices([0, 1, 2, 3, 5, 8, 12, 20], weights=[2, 3, 4, 4, 5, 6, 6, 4])[0],
            ))
        created = Product.objects.bulk_create(products)
        in_stock = sum(1 for p in created if p.stock > 0)
        self.stdout.write(self.style.SUCCESS(f'Создано товаров: {len(created)} (в наличии: {in_stock})'))
