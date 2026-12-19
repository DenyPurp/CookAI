from rest_framework import serializers
from .models import Product, InventoryItem, User, Recipe
from .recipe_stub import (
    DISH_TYPE_LABELS, METHOD_LABELS, APPLIANCE_LABELS,
)

class ProductSerializer(serializers.ModelSerializer):

    category_display = serializers.CharField(source='get_category_display', read_only=True)

    # Новые поля для чтения
    allergens_display = serializers.SerializerMethodField()
    is_gluten_free = serializers.SerializerMethodField()
    is_lactose_free = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'calories', 'protein', 'fat', 'carbs',
            'category', 'category_display',
            'allergens', 'allergens_display',
            'is_vegetarian', 'is_vegan',
            'is_gluten_free', 'is_lactose_free'
        ]

    def get_allergens_display(self, obj):
        # Переводим коды ['milk', 'gluten'] в подписи ['Молоко', 'Глютен']
        return [dict(Product.Allergen.choices).get(code, code) for code in obj.allergens]

    def get_is_gluten_free(self, obj):
        return 'gluten' not in obj.allergens

    def get_is_lactose_free(self, obj):
        return 'milk' not in obj.allergens

    def validate_allergens(self, value):
        allowed_codes = dict(Product.Allergen.choices).keys()
        for code in value:
            if code not in allowed_codes:
                raise serializers.ValidationError(f"Неизвестный аллерген: {code}")
        return value

    def validate(self, attrs):
        instance = getattr(self, 'instance', None)

        def current(field, default=None):
            if field in attrs:
                return attrs[field]
            if instance is not None:
                return getattr(instance, field)
            return default

        allergens = current('allergens', []) or []
        is_vegan = bool(current('is_vegan', False))
        is_vegetarian = bool(current('is_vegetarian', False))
        category = current('category', Product.Category.GROCERY)
        allergen_set = set(allergens)

        if is_vegan and not is_vegetarian:
            raise serializers.ValidationError(
                "Веганский продукт должен быть вегетарианским."
            )

        vegan_forbidden = {'milk', 'eggs', 'fish', 'crustaceans'}
        if is_vegan and allergen_set & vegan_forbidden:
            raise serializers.ValidationError(
                "Веганский продукт не может содержать аллергены "
                "молока, яиц, рыбы или ракообразных."
            )

        meat_categories = {
            Product.Category.MEAT,
            Product.Category.POULTRY,
            Product.Category.FISH,
        }
        if category in meat_categories:
            if is_vegetarian or is_vegan:
                raise serializers.ValidationError(
                    "Для мяса, птицы и рыбы диетические флаги должны быть выключены."
                )
            return attrs

        if category == Product.Category.DAIRY or 'milk' in allergen_set:
            if is_vegan or not is_vegetarian:
                raise serializers.ValidationError(
                    "Молочный продукт или продукт с аллергеном milk "
                    "должен быть вегетарианским и не веганским."
                )

        if category == Product.Category.EGGS or 'eggs' in allergen_set:
            if is_vegan or not is_vegetarian:
                raise serializers.ValidationError(
                    "Продукт из яиц должен быть вегетарианским и не веганским."
                )

        return attrs

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'password', 'email')

    def create(self, validated_data):
        # Создаем пользователя с хэшированным паролем
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user

class InventoryItemSerializer(serializers.ModelSerializer):
    # Добавляем поля из связанного продукта, чтобы фронтенду не делать лишние запросы
    product_name = serializers.ReadOnlyField(source='product.name')
    product_category = serializers.ReadOnlyField(source='product.category_display') # Если у Product есть этот метод
    calories = serializers.ReadOnlyField(source='product.calories')

    class Meta:
        model = InventoryItem
        fields = [
            'id',
            'product',         # ID продукта (нужно для POST)
            'product_name',    # Название (для отображения)
            'product_category',# Категория (для отображения)
            'calories',        # Калорийность (для отображения)
            'quantity',
            'unit'
        ]

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Количество должно быть больше нуля.")
        return value

class KBJUGoalSerializer(serializers.Serializer):
    calories = serializers.FloatField(min_value=0, required=False)
    protein = serializers.FloatField(min_value=0, required=False)
    fat = serializers.FloatField(min_value=0, required=False)
    carbs = serializers.FloatField(min_value=0, required=False)


class RecipeGenerateFilterSerializer(serializers.Serializer):
    """Валидация тела POST /api/recipes/generate/ (фильтры из раздела 2)."""

    dish_type = serializers.ChoiceField(
        choices=list(DISH_TYPE_LABELS.keys()), required=False, allow_null=True,
    )
    meal = serializers.ChoiceField(
        choices=['breakfast', 'lunch', 'dinner', 'snack'], required=False, allow_null=True,
    )
    method = serializers.ChoiceField(
        choices=list(METHOD_LABELS.keys()), required=False, allow_null=True,
    )
    appliances = serializers.ListField(
        child=serializers.ChoiceField(choices=list(APPLIANCE_LABELS.keys())),
        required=False, allow_empty=True,
    )
    servings = serializers.IntegerField(min_value=1, max_value=12, required=False, default=2)
    difficulty = serializers.ChoiceField(
        choices=['easy', 'medium', 'hard'], required=False, allow_null=True,
    )
    budget = serializers.ChoiceField(
        choices=['low', 'medium', 'high'], required=False, allow_null=True,
    )
    cuisine = serializers.ChoiceField(
        choices=['russian', 'italian', 'asian', 'georgian', 'mediterranean', 'any'],
        required=False, default='any',
    )
    exclude_product_ids = serializers.ListField(
        child=serializers.IntegerField(), required=False, allow_empty=True,
    )
    kbju_goal = KBJUGoalSerializer(required=False, allow_null=True)
    allergens = serializers.ListField(
        child=serializers.ChoiceField(choices=[c[0] for c in Product.Allergen.choices]),
        required=False, allow_empty=True,
    )
    diet = serializers.ChoiceField(
        choices=['none', 'vegetarian', 'vegan', 'gluten_free', 'lactose_free'],
        required=False, default='none',
    )

    def validate_appliances(self, value):
        if len(set(value)) != len(value):
            raise serializers.ValidationError("Приборы не должны повторяться.")
        if 'none' in value and len(value) > 1:
            raise serializers.ValidationError(
                "«Без приборов» нельзя сочетать с другими приборами."
            )
        return value

    def validate_exclude_product_ids(self, value):
        if not value:
            return value
        existing = set(
            Product.objects.filter(id__in=value).values_list('id', flat=True)
        )
        missing = [pid for pid in value if pid not in existing]
        if missing:
            raise serializers.ValidationError(
                f"Неизвестные id продуктов: {missing}."
            )
        return value

    def validate_kbju_goal(self, value):
        # Пустой объект равен null по ТЗ.
        if value is not None and not value:
            return None
        return value


class RecipeCardSerializer(serializers.ModelSerializer):
    """Карточка сохранения для ответа генерации и истории."""

    class Meta:
        model = Recipe
        fields = [
            'id', 'title', 'payload', 'filters', 'source',
            'is_favorite', 'reaction', 'created_at',
        ]
        read_only_fields = fields

class RecipePatchSerializer(serializers.Serializer):
    """PATCH /api/recipes/<id>/ — только избранное и оценка."""

    is_favorite = serializers.BooleanField(required=False)
    reaction = serializers.ChoiceField(
        choices=['', 'like', 'dislike'], required=False,
    )

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(
                "Можно изменить только избранное и оценку."
            )
        return attrs