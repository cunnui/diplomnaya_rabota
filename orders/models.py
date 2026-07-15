from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from products.models import ProductVariant


class Order(models.Model):
    class DeliveryMethod(models.TextChoices):
        COURIER = 'courier', 'Курьерская доставка'
        PICKUP = 'pickup', 'Самовывоз'

    class PaymentMethod(models.TextChoices):
        CASH = 'cash', 'Наличными при получении'
        CARD = 'card', 'Картой при получении'

    class Status(models.TextChoices):
        NEW = 'new', 'Новый'
        PROCESSING = 'processing', 'В обработке'
        SENT = 'sent', 'Отправлен'
        COMPLETED = 'completed', 'Завершён'
        CANCELED = 'canceled', 'Отменён'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    full_name = models.CharField('Получатель', max_length=150)
    phone = models.CharField('Телефон', max_length=30)
    address = models.TextField('Адрес доставки')
    comment = models.TextField('Комментарий', blank=True)
    delivery_method = models.CharField(max_length=20, choices=DeliveryMethod.choices, default=DeliveryMethod.COURIER)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'

    @property
    def total_price(self):
        return sum(item.total_price for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    variant = models.ForeignKey(ProductVariant, on_delete=models.PROTECT)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gte=1), name='order_item_quantity_positive')]

    @property
    def total_price(self):
        return self.price * self.quantity
