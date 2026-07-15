from decimal import Decimal

import django.core.validators
from django.db import migrations, models


def normalize_existing_products_and_variants(apps, schema_editor):
    Product = apps.get_model('products', 'Product')
    ProductVariant = apps.get_model('products', 'ProductVariant')
    CartItem = apps.get_model('cart', 'CartItem')
    OrderItem = apps.get_model('orders', 'OrderItem')

    # Free products are not supported: keep existing records valid before adding the DB check.
    Product.objects.filter(price__lte=0).update(price=Decimal('0.01'))

    duplicates = (ProductVariant.objects.values('product_id', 'color_id', 'size_id')
                  .annotate(duplicate_count=models.Count('id'), total_stock=models.Sum('stock'))
                  .filter(duplicate_count__gt=1))
    for duplicate in duplicates:
        variants = ProductVariant.objects.filter(
            product_id=duplicate['product_id'], color_id=duplicate['color_id'], size_id=duplicate['size_id'],
        ).order_by('id')
        keeper = variants.first()
        duplicate_ids = list(variants.exclude(pk=keeper.pk).values_list('id', flat=True))

        for old_variant_id in duplicate_ids:
            for cart_item in CartItem.objects.filter(variant_id=old_variant_id):
                existing = CartItem.objects.filter(cart_id=cart_item.cart_id, variant_id=keeper.pk).first()
                if existing:
                    existing.quantity += cart_item.quantity
                    existing.save(update_fields=('quantity',))
                    cart_item.delete()
                else:
                    cart_item.variant_id = keeper.pk
                    cart_item.save(update_fields=('variant',))
            OrderItem.objects.filter(variant_id=old_variant_id).update(variant_id=keeper.pk)

        keeper.stock = duplicate['total_stock']
        keeper.save(update_fields=('stock',))
        ProductVariant.objects.filter(pk__in=duplicate_ids).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('products', '0008_favorite_review'),
        ('cart', '0004_cartitem_price_and_quantity_validation'),
        ('orders', '0003_orderitem_quantity_validation'),
    ]

    operations = [
        migrations.RunPython(normalize_existing_products_and_variants, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='category', name='slug', field=models.SlugField(db_index=True, unique=True),
        ),
        migrations.AlterField(
            model_name='product', name='price',
            field=models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))], verbose_name='Цена'),
        ),
        migrations.AddConstraint(
            model_name='product',
            constraint=models.CheckConstraint(condition=models.Q(('price__gt', 0)), name='product_price_positive'),
        ),
        migrations.AddConstraint(
            model_name='productvariant',
            constraint=models.UniqueConstraint(fields=('product', 'color', 'size'), name='unique_product_color_size'),
        ),
        migrations.AddConstraint(
            model_name='productvariant',
            constraint=models.CheckConstraint(condition=models.Q(('stock__gte', 0)), name='variant_stock_non_negative'),
        ),
    ]
