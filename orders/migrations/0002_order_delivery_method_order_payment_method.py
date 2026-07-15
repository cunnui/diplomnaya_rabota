from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('orders', '0001_initial')]

    operations = [
        migrations.AddField(model_name='order', name='delivery_method', field=models.CharField(choices=[('courier', 'Курьерская доставка'), ('pickup', 'Самовывоз')], default='courier', max_length=20)),
        migrations.AddField(model_name='order', name='payment_method', field=models.CharField(choices=[('cash', 'Наличными при получении'), ('card', 'Картой при получении')], default='cash', max_length=20)),
    ]
