from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Product, InventoryItem
from .serializers import ProductSerializer, RegisterSerializer, InventoryItemSerializer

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