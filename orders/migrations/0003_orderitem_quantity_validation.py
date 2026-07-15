from django.core.validators import MinValueValidator
from django.db import migrations, models


def remove_zero_quantity_items(apps, schema_editor):
    apps.get_model('orders', 'OrderItem').objects.filter(quantity__lt=1).delete()


class Migration(migrations.Migration):
    dependencies = [('orders', '0002_order_delivery_method_order_payment_method')]

    operations = [
        migrations.RunPython(remove_zero_quantity_items, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='orderitem',
            name='quantity',
            field=models.PositiveIntegerField(validators=[MinValueValidator(1)]),
        ),
        migrations.AddConstraint(
            model_name='orderitem',
            constraint=models.CheckConstraint(condition=models.Q(('quantity__gte', 1)), name='order_item_quantity_positive'),
        ),
    ]
