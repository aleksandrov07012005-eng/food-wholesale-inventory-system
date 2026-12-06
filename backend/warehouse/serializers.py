from rest_framework import serializers
from . import models as wh_models


def get_wh_model(target_name):
    target = target_name.lower()
    for obj in vars(wh_models).values():
        if isinstance(obj, type) and obj.__name__.lower() == target:
            return obj
    raise LookupError(f'Модель {target_name} не найдена')


Product = get_wh_model('Product')
Supplier = get_wh_model('Supplier')
StorageLocation = get_wh_model('StorageLocation')
Batch = get_wh_model('Batch')
SalesHistory = get_wh_model('SalesHistory')
Forecast = get_wh_model('Forecast')
PurchaseRecommendation = get_wh_model('PurchaseRecommendation')


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        extra_kwargs = {
            'created_at': {'required': False},
        }


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'
        extra_kwargs = {
            'created_at': {'required': False},
        }


class StorageLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageLocation
        fields = '__all__'


class BatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Batch
        fields = '__all__'
        extra_kwargs = {
            'created_at': {'required': False},
        }


class SalesHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SalesHistory
        fields = '__all__'


class ForecastSerializer(serializers.ModelSerializer):
    class Meta:
        model = Forecast
        fields = '__all__'


class PurchaseRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseRecommendation
        fields = '__all__'