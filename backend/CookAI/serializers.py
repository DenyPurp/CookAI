from rest_framework import serializers
from .models import Product, InventoryItem, User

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

