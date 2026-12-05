import csv
import os
from datetime import date, timedelta
from pathlib import Path
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from warehouse.serializers import get_wh_model

Product = get_wh_model('Product')
Supplier = get_wh_model('Supplier')
StorageLocation = get_wh_model('StorageLocation')
Batch = get_wh_model('Batch')
SalesHistory = get_wh_model('SalesHistory')


def with_created_at(model_cls, data):
    if any(f.name == 'created_at' for f in model_cls._meta.fields):
        data['created_at'] = timezone.now()
    return data


def main():
    supplier = Supplier.objects.first()
    if not supplier:
        supplier = Supplier.objects.create(
            **with_created_at(
                Supplier,
                {
                    'name': 'ООО "Молопродукт"',
                    'contact_info': 'sales@moloprodukt.ru',
                    'lead_time_days': 3,
                },
            )
        )

    location = StorageLocation.objects.first()
    if not location:
        location = StorageLocation.objects.create(
            zone='Зона А',
            rack='Стеллаж 01',
            cell='Ячейка 1',
            capacity=5000,
        )

    demo_products = [
        {'sku': 'SKU-001', 'name': 'Молоко 3,2 %', 'category': 'Молочная продукция', 'shelf_life_days': 14, 'min_stock': 150},
        {'sku': 'SKU-002', 'name': 'Сыр "Президент"', 'category': 'Сыры', 'shelf_life_days': 45, 'min_stock': 80},
        {'sku': 'SKU-003', 'name': 'Йогурт 2,5 %', 'category': 'Молочная продукция', 'shelf_life_days': 21, 'min_stock': 120},
    ]

    if Product.objects.count() < 3:
        for item in demo_products:
            if not Product.objects.filter(sku=item['sku']).exists():
                Product.objects.create(**with_created_at(Product, dict(item)))

    products = list(Product.objects.order_by('id')[:3])
    today = date.today()

    if Batch.objects.count() == 0:
        demo_batches = [
            (products[0], 'П-204', 120, today - timedelta(days=20), today - timedelta(days=2), 'Заблокирован'),
            (products[0], 'П-219', 300, today - timedelta(days=2), today + timedelta(days=12), 'На хранении'),
            (products[1], 'П-188', 180, today - timedelta(days=5), today + timedelta(days=30), 'На хранении'),
            (products[2], 'П-231', 240, today - timedelta(days=3), today + timedelta(days=15), 'На хранении'),
        ]
        for prod, number, qty, prod_dt, exp_dt, st in demo_batches:
            Batch.objects.create(
                **with_created_at(
                    Batch,
                    {
                        'product': prod,
                        'supplier': supplier,
                        'location': location,
                        'batch_number': number,
                        'quantity': qty,
                        'production_date': prod_dt,
                        'expiry_date': exp_dt,
                        'status': st,
                    },
                )
            )

    if SalesHistory.objects.count() == 0:
        csv_path = Path(__file__).resolve().parent.parent / 'ml_module' / 'synthetic_sales.csv'
        id_map = {1: products[0].id, 2: products[1].id, 3: products[2].id}
        rows = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                rows.append(
                    SalesHistory(
                        product_id=id_map[int(row['product_id'])],
                        sale_date=row['sale_date'],
                        quantity=int(row['quantity']),
                    )
                )
        SalesHistory.objects.bulk_create(rows)

    print(
        f'Товаров: {Product.objects.count()} | Партий: {Batch.objects.count()} | '
        f'Записей продаж: {SalesHistory.objects.count()}'
    )


if __name__ == '__main__':
    main()