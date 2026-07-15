from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import migrations, models


def copy_product_prices(apps, schema_editor):
    CartItem = apps.get_model('cart', 'CartItem')
    for item in CartItem.objects.select_related('variant__product'):
        item.price = item.variant.product.price
        item.save(update_fields=('price',))


class Migration(migrations.Migration):
    dependencies = [('cart', '0003_cartitem_unique_cart_variant')]

    operations = [
        migrations.AddField(
            model_name='cartitem',
            name='price',
            field=models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=12),
            preserve_default=False,
        ),
        migrations.RunPython(copy_product_prices, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='cartitem',
            name='quantity',
            field=models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)]),
        ),
        migrations.AddConstraint(
            model_name='cartitem',
            constraint=models.CheckConstraint(condition=models.Q(('quantity__gte', 1)), name='cart_item_quantity_positive'),
        ),
    ]
