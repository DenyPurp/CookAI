from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from rest_framework.permissions import AllowAny
from CookAI.views import (
    ProductViewSet, RegisterView, InventoryViewSet, RecipeViewSet,
    RecipeExportTxtView, RecipeExportPdfView,
)

from .views import health_check

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'inventory', InventoryViewSet, basename='inventory')
router.register(r'recipes', RecipeViewSet, basename='recipe')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health_check'),

    path('api/token/', TokenObtainPairView.as_view(permission_classes=[AllowAny]), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/register/', RegisterView.as_view({'post': 'create'}), name='register'),

    # Экспорт — до include(router.urls), путь ровно как в ТЗ, без слэша.
    path('api/recipes/<int:pk>/export.txt', RecipeExportTxtView.as_view(), name='recipe-export-txt'),
    path('api/recipes/<int:pk>/export.pdf', RecipeExportPdfView.as_view(), name='recipe-export-pdf'),

    path('api/', include(router.urls)),
]