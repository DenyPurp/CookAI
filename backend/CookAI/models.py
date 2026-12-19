from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models
from decimal import Decimal

#Класс продукта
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
        GREENS = 'зелень', 'Зелень'
        MUSHROOMS = 'грибы', 'Грибы'
        NUTS = 'орехи', 'Орехи'
        GROCERY = 'бакалея', 'Бакалея'

    class Allergen(models.TextChoices):
        GLUTEN = 'gluten', 'Глютен'
        MILK = 'milk', 'Молоко'
        EGGS = 'eggs', 'Яйца'
        FISH = 'fish', 'Рыба'
        CRUSTACEANS = 'crustaceans', 'Ракообразные'
        NUTS = 'nuts', 'Орехи'
        PEANUTS = 'peanuts', 'Арахис'
        SOY = 'soy', 'Соя'
        SESAME = 'sesame', 'Кунжут'

    name = models.CharField(max_length=100, unique=True, verbose_name="Название продукта")

    calories = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)],
                                   verbose_name="Калории (на 100г)")
    protein = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)],
                                  verbose_name="Белки (на 100г)")
    fat = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)],
                              verbose_name="Жиры (на 100г)")
    carbs = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)],
                                verbose_name="Углеводы (на 100г)")

    category = models.CharField(max_length=50, choices=Category.choices, default=Category.GROCERY,
                                verbose_name="Категория")

    # Новые поля
    allergens = models.JSONField(default=list, blank=True, verbose_name="Аллергены (коды)")
    is_vegetarian = models.BooleanField(default=False, verbose_name="Вегетарианское")
    is_vegan = models.BooleanField(default=False, verbose_name="Веганское")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ['name']  # Сортировка по имени по умолчанию

#Класс Инвентаря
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

#Класс Рецепта
class Recipe(models.Model):
    class Source(models.TextChoices):
        STUB = 'stub', 'Заглушка'
        MODEL = 'model', 'Модель'

    class Reaction(models.TextChoices):
        LIKE = 'like', 'Нравится'
        DISLIKE = 'dislike', 'Не нравится'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recipes',
        verbose_name="Пользователь",
    )
    title = models.CharField(max_length=200, verbose_name="Название")
    payload = models.JSONField(verbose_name="Рецепт (JSON)")
    filters = models.JSONField(default=dict, verbose_name="Фильтры запроса")
    inventory_snapshot = models.JSONField(default=list, verbose_name="Снимок инвентаря")
    source = models.CharField(
        max_length=16,
        choices=Source.choices,
        default=Source.STUB,
        verbose_name="Источник",
    )
    is_favorite = models.BooleanField(default=False, verbose_name="В избранном")
    reaction = models.CharField(
        max_length=16,
        choices=Reaction.choices,
        blank=True,
        default='',
        verbose_name="Оценка",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")

    class Meta:
        verbose_name = "Рецепт"
        verbose_name_plural = "Рецепты"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'is_favorite']),
        ]

    def __str__(self):
        return f"{self.title} ({self.user.username})"