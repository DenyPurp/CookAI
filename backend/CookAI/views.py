from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Product
from .serializers import ProductSerializer, RegisterSerializer

class ProductViewSet(viewsets.ModelViewSet):
    """
    API для работы с продуктами.
    Автоматически предоставляет GET, POST, PUT, PATCH, DELETE.
    """
    queryset = Product.objects.all().order_by('id')
    serializer_class = ProductSerializer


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