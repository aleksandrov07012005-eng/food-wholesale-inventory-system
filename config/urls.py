from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from warehouse.views import (
    login_view,
    me_view,
    ProductViewSet,
    SupplierViewSet,
    StorageLocationViewSet,
    BatchViewSet,
    SalesHistoryViewSet,
    ForecastViewSet,
    PurchaseRecommendationViewSet,
)

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'suppliers', SupplierViewSet, basename='supplier')
router.register(r'locations', StorageLocationViewSet, basename='location')
router.register(r'batches', BatchViewSet, basename='batch')
router.register(r'sales-history', SalesHistoryViewSet, basename='sales-history')
router.register(r'forecasts', ForecastViewSet, basename='forecast')
router.register(r'recommendations', PurchaseRecommendationViewSet, basename='recommendation')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/login/', login_view, name='api-login'),
    path('api/me/', me_view, name='api-me'),
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]