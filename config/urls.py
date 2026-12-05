from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from warehouse.views import (
    ProductViewSet,
    BatchViewSet,
    SalesHistoryViewSet,
    ForecastViewSet,
    PurchaseRecommendationViewSet,
)

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'batches', BatchViewSet, basename='batch')
router.register(r'sales-history', SalesHistoryViewSet, basename='sales-history')
router.register(r'forecasts', ForecastViewSet, basename='forecast')
router.register(r'recommendations', PurchaseRecommendationViewSet, basename='recommendation')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]