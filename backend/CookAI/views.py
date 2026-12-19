from decimal import Decimal

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Product, InventoryItem
from .serializers import ProductSerializer, RegisterSerializer, InventoryItemSerializer
from django.conf import settings
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from .models import Product, InventoryItem, Recipe
from .serializers import (
    ProductSerializer, RegisterSerializer, InventoryItemSerializer,
    RecipeGenerateFilterSerializer, RecipeCardSerializer,
)
from .recipe_stub import generate_recipe, RecipeGenerationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from .serializers import (
    ProductSerializer, RegisterSerializer, InventoryItemSerializer,
    RecipeGenerateFilterSerializer, RecipeCardSerializer,
    RecipePatchSerializer,
)
from .recipe_export import render_recipe_txt, render_recipe_pdf


def _json_safe(value):
    """JSONField не принимает Decimal: кладём обычные JSON-числа."""
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value

class ProductViewSet(viewsets.ModelViewSet):
    """
    API для работы с продуктами.
    Автоматически предоставляет GET, POST, PUT, PATCH, DELETE.
    """
    queryset = Product.objects.all().order_by('id')
    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.all().order_by('name')

        # Поиск по названию
        search_query = self.request.query_params.get('search', None)
        if search_query:
            queryset = queryset.filter(name__icontains=search_query.strip())

        # Фильтр по категории
        category_query = self.request.query_params.get('category', None)
        if category_query:
            # Проверяем, что категория существует
            valid_categories = [choice[0] for choice in Product.Category.choices]
            if category_query not in valid_categories:
                # Если категория неверная, возвращаем 400 (можно бросить исключение)
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"category": "Неизвестная категория"})
            queryset = queryset.filter(category=category_query)

        return queryset

class RegisterView(viewsets.ViewSet):
    permission_classes = [AllowAny]  # Разрешаем доступ без токена

    def create(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Генерируем токены для нового пользователя
            refresh = RefreshToken.for_user(user)

            return Response({
                'user': {
                    'username': user.username,
                    'email': user.email
                },
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class InventoryViewSet(viewsets.ModelViewSet):
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]  # Только для авторизованных

    def get_queryset(self):
        # Возвращаем ТОЛЬКО инвентарь текущего пользователя
        return InventoryItem.objects.filter(user=self.request.user).select_related('product')

    def perform_create(self, serializer):
        # При создании автоматически подставляем текущего пользователя
        # и используем update_or_create, чтобы не было дублей
        product = serializer.validated_data.get('product')
        quantity = serializer.validated_data.get('quantity')
        unit = serializer.validated_data.get('unit')

        item, created = InventoryItem.objects.update_or_create(
            user=self.request.user,
            product=product,
            defaults={'quantity': quantity, 'unit': unit}
        )

        pass

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data.get('product')
        quantity = serializer.validated_data.get('quantity')
        unit = serializer.validated_data.get('unit')

        # Обновляем, если уже есть, или создаем нового
        item, created = InventoryItem.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity, 'unit': unit}
        )

        # Возвращаем сериализованные данные
        response_serializer = self.get_serializer(item)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class RecipeViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeCardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Recipe.objects.filter(user=self.request.user).order_by('-created_at')

        favorite = self.request.query_params.get('favorite')
        if favorite not in (None, ''):
            if favorite in ('1', 'true', 'True'):
                qs = qs.filter(is_favorite=True)
            else:
                raise ValidationError(
                    {"favorite": "Параметр favorite принимает только 1/true."}
                )
        return qs

    def partial_update(self, request, *args, **kwargs):
        recipe = self.get_object()  # чужой id → 404

        forbidden = {'payload', 'title', 'filters', 'source', 'user', 'created_at'}
        if forbidden & set(request.data.keys()):
            return Response(
                {'detail': 'Можно изменить только избранное и оценку.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = RecipePatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        for field, value in serializer.validated_data.items():
            setattr(recipe, field, value)
        recipe.save(update_fields=list(serializer.validated_data.keys()))

        return Response(RecipeCardSerializer(recipe).data)

    @action(detail=False, methods=['post'], url_path='generate')
    def generate(self, request):
        # 1. Валидируем фильтры.
        filter_serializer = RecipeGenerateFilterSerializer(data=request.data)
        filter_serializer.is_valid(raise_exception=True)
        filters = _json_safe(dict(filter_serializer.validated_data))

        # 2. Проверяем флаг генератора.
        generator = getattr(settings, 'RECIPE_GENERATOR', 'stub')
        if generator == 'model':
            return Response(
                {'detail': 'Модель ещё не подключена'},
                status=status.HTTP_501_NOT_IMPLEMENTED,
            )
        if generator != 'stub':
            return Response(
                {'detail': f'Неизвестный генератор: {generator}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # 3. Читаем инвентарь текущего пользователя и преобразуем в список dict.
        inventory_items = []
        for item in (
            InventoryItem.objects.filter(user=request.user)
            .select_related('product')
            .order_by('id')
        ):
            product = item.product
            inventory_items.append({
                'product_id': product.id,
                'name': product.name,
                'category': product.category,
                'calories': product.calories,
                'protein': product.protein,
                'fat': product.fat,
                'carbs': product.carbs,
                'allergens': list(product.allergens or []),
                'is_vegetarian': product.is_vegetarian,
                'is_vegan': product.is_vegan,
                'quantity': item.quantity,
                'unit': item.unit,
            })

        # 4. Собираем рецепт заглушкой.
        try:
            payload = generate_recipe(inventory_items, filters)
        except RecipeGenerationError as exc:
            return Response(
                {'detail': exc.message},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 5. Сохраняем строку истории до ответа клиенту.
        recipe = Recipe.objects.create(
            user=request.user,
            title=payload['title'],
            payload=payload,
            filters=filters,
            inventory_snapshot=[
                {
                    'product_id': it['product_id'],
                    'name': it['name'],
                    'quantity': str(it['quantity']),
                    'unit': it['unit'],
                }
                for it in inventory_items
            ],
            source=Recipe.Source.STUB,
        )

        serializer = RecipeCardSerializer(recipe)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class RecipeExportTxtView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        recipe = get_object_or_404(Recipe, pk=pk, user=request.user)
        text = render_recipe_txt(recipe)
        response = HttpResponse(text, content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = (
            f'attachment; filename="recipe-{recipe.id}.txt"'
        )
        return response


class RecipeExportPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        recipe = get_object_or_404(Recipe, pk=pk, user=request.user)
        try:
            pdf_bytes = render_recipe_pdf(recipe)
        except FileNotFoundError as exc:
            return Response(
                {'detail': str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = (
            f'attachment; filename="recipe-{recipe.id}.pdf"'
        )
        return response