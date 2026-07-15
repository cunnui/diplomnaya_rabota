from django.db import migrations, models
from django.db.models import Count, Sum


def merge_duplicate_cart_items(apps, schema_editor):
    CartItem = apps.get_model('cart', 'CartItem')
    duplicates = (CartItem.objects.values('cart_id', 'variant_id')
                  .annotate(item_count=Count('id'), total_quantity=Sum('quantity'))
                  .filter(item_count__gt=1))
    for duplicate in duplicates:
        items = CartItem.objects.filter(cart_id=duplicate['cart_id'], variant_id=duplicate['variant_id']).order_by('id')
        first = items.first()
        first.quantity = duplicate['total_quantity']
        first.save(update_fields=('quantity',))
        items.exclude(pk=first.pk).delete()


def remove_invalid_cart_items(apps, schema_editor):
    apps.get_model('cart', 'CartItem').objects.filter(quantity__lt=1).delete()


class Migration(migrations.Migration):
    dependencies = [('cart', '0002_cart_user')]

    operations = [
        migrations.RunPython(merge_duplicate_cart_items, migrations.RunPython.noop),
        migrations.RunPython(remove_invalid_cart_items, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name='cartitem',
            constraint=models.UniqueConstraint(fields=('cart', 'variant'), name='unique_cart_variant'),
        ),
    ]
