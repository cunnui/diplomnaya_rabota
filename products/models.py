from decimal import Decimal

from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings
from django.core.validators import MaxValueValidator


class Category(models.Model):
    title = models.CharField('Название', max_length=25)
    slug = models.SlugField(unique=True, db_index=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = "Категории"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Категория"
    )
    title = models.CharField("Название", max_length=255, db_index=True)
    description = models.TextField("Описание")
    price = models.DecimalField("Цена", max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["price"]), ]
        constraints = [models.CheckConstraint(condition=models.Q(price__gt=0), name='product_price_positive')]

    def __str__(self):
        return self.title


class Favorite(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='favorites')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='favorite_entries')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'product'], name='unique_user_favorite')]
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField('Текст отзыва', max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [models.UniqueConstraint(fields=['user', 'product'], name='unique_user_review')]
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Товар"
    )
    image = models.ImageField(upload_to='products/gallary', verbose_name="Изображение")

    class Meta:
        verbose_name = "Фотография товара"
        verbose_name_plural = "Фотографии товаров"

    def __str__(self):
        return f"Фото для {self.product.title}"


class Color(models.Model):
    name = models.CharField("Название", max_length=30)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Цвет"
        verbose_name_plural = "Цвета"


class Size(models.Model):
    name = models.CharField("Размер", max_length=10)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Размер"
        verbose_name_plural = "Размеры"


class ProductVariant(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
        verbose_name="Товар"
    )

    color = models.ForeignKey(
        Color,
        on_delete=models.CASCADE,
        verbose_name="Цвет"
    )

    size = models.ForeignKey(
        Size,
        on_delete=models.CASCADE,
        verbose_name="Размер"
    )

    stock = models.PositiveIntegerField(
        "Количество",
        default=0
    )

    class Meta:
        verbose_name = "Вариант товара"
        verbose_name_plural = "Варианты товаров"
        constraints = [
            models.UniqueConstraint(fields=('product', 'color', 'size'), name='unique_product_color_size'),
            models.CheckConstraint(condition=models.Q(stock__gte=0), name='variant_stock_non_negative'),
        ]

    def __str__(self):
        return f"{self.product} | {self.color} | {self.size}"


class Slider(models.Model):
    title = models.CharField(max_length=225, verbose_name='Заголовок')
    image = models.ImageField(upload_to="slider/", verbose_name='Изображение')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title
