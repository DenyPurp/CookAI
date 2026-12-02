from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models
from decimal import Decimal

class Product(models.Model):
    class Category(models.TextChoices):
        VEGETABLES = "овощи", "Овощи"
        FRUITS = "фрукты", "Фрукты"
        GRAINS = "крупы", "Крупы"
        MEAT = "мясо", "Мясо"
        POULTRY = "птица", "Птица"
        FISH = "рыба", "Рыба"
        DAIRY = "молочный", "Молочный"
        EGGS = "яйца", "Яйца"
        OILS = "масла", "Масла"
        LEGUMES = "бобовые", "Бобовые"
        BREAD = "хлеб", "Хлеб"

    name = models.CharField(max_length=200)
    calories = models.FloatField(help_text="ккал на 100 г")
    protein = models.FloatField(help_text="белки, г на 100 г")
    fat = models.FloatField(help_text="жиры, г на 100 г")
    carbs = models.FloatField(help_text="углеводы, г на 100 г")
    category = models.CharField(max_length=100, choices=Category.choices)

    class Meta:
        db_table = "Products"
        ordering = ["name"]

    def __str__(self):
        return self.name


class InventoryItem(models.Model):
    class UnitChoices(models.TextChoices):
        GRAMS = 'g', 'Граммы'
        MILLILITERS = 'ml', 'Миллилитры'
        PIECES = 'pcs', 'Штуки'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inventory', verbose_name="Пользователь")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Продукт")

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Количество"
    )
    unit = models.CharField(
        max_length=10,
        choices=UnitChoices.choices,
        default=UnitChoices.GRAMS,
        verbose_name="Единица измерения"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Продукт в инвентаре"
        verbose_name_plural = "Инвентарь"
        # Один продукт у пользователя должен быть только один раз
        constraints = [
            models.UniqueConstraint(fields=['user', 'product'], name='unique_user_product')
        ]

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.quantity} {self.unit})"