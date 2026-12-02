from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.permissions import AllowAny 
from CookAI.views import ProductViewSet, RegisterView

# Импорты наших представлений
from .views import health_check  # или откуда он у тебя импортируется
from CookAI.views import ProductViewSet, RegisterView, InventoryViewSet

# Создаем роутер и регистрируем ViewSet
router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'inventory', InventoryViewSet, basename='inventory')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health_check'),

    path('api/token/', TokenObtainPairView.as_view(permission_classes=[AllowAny]), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/register/', RegisterView.as_view({'post': 'create'}), name='register'), #Регистрация
    # Подключаем все URL-адреса, сгенерированные роутером
    path('api/', include(router.urls)),
]