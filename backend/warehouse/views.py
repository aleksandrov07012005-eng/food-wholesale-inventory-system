import csv
import io
import sys
from datetime import date
from pathlib import Path
import pandas as pd
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.db.models import Sum
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .permissions import (
    IsManagementOrReadOnly,
    IsWarehouseOrReadOnly,
    IsCommercialOrManagement,
)
from .serializers import (
    Product,
    Supplier,
    StorageLocation,
    Batch,
    SalesHistory,
    Forecast,
    PurchaseRecommendation,
    ProductSerializer,
    SupplierSerializer,
    StorageLocationSerializer,
    BatchSerializer,
    SalesHistorySerializer,
    ForecastSerializer,
    PurchaseRecommendationSerializer,
)

ML_DIR = Path(settings.BASE_DIR).parent / 'ml_module'
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from forecast_model import train_and_evaluate, predict_demand
from purchase_plan import calculate_purchase_plan


def model_has_field(model_cls, field_name):
    return any(f.name == field_name for f in model_cls._meta.fields)


def get_user_role(user):
    if user.is_superuser:
        return 'Системный администратор'
    groups = list(user.groups.values_list('name', flat=True))
    return groups[0] if groups else 'Пользователь'


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    login_value = request.data.get('username', '').strip()
    password = request.data.get('password', '')
    user = authenticate(username=login_value, password=password)

    if not user and '@' in login_value:
        user_model = get_user_model()
        found = user_model.objects.filter(email=login_value).first()
        if found:
            user = authenticate(username=found.username, password=password)

    if not user:
        return Response(
            {'error': 'Неверный логин или пароль.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        'token': token.key,
        'username': user.username,
        'role': get_user_role(user),
        'is_superuser': user.is_superuser,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    return Response({
        'username': request.user.username,
        'role': get_user_role(request.user),
        'is_superuser': request.user.is_superuser,
    })


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by('id')
    serializer_class = ProductSerializer
    permission_classes = [IsManagementOrReadOnly]

    def perform_create(self, serializer):
        if model_has_field(Product, 'created_at') and 'created_at' not in serializer.validated_data:
            serializer.save(created_at=timezone.now())
        else:
            serializer.save()


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all().order_by('id')
    serializer_class = SupplierSerializer
    permission_classes = [IsManagementOrReadOnly]

    def perform_create(self, serializer):
        if model_has_field(Supplier, 'created_at') and 'created_at' not in serializer.validated_data:
            serializer.save(created_at=timezone.now())
        else:
            serializer.save()


class StorageLocationViewSet(viewsets.ModelViewSet):
    queryset = StorageLocation.objects.all().order_by('id')
    serializer_class = StorageLocationSerializer
    permission_classes = [IsManagementOrReadOnly]


class BatchViewSet(viewsets.ModelViewSet):
    queryset = Batch.objects.all().order_by('expiry_date')
    serializer_class = BatchSerializer
    permission_classes = [IsWarehouseOrReadOnly]

    def perform_create(self, serializer):
        if model_has_field(Batch, 'created_at') and 'created_at' not in serializer.validated_data:
            serializer.save(created_at=timezone.now())
        else:
            serializer.save()

    @action(detail=False, methods=['get'])
    def fefo(self, request):
        today = date.today()
        Batch.objects.filter(expiry_date__lt=today).exclude(
            status__in=['Заблокирован', 'Списан', 'Отгружен']
        ).update(status='Заблокирован')

        valid_batches = Batch.objects.filter(
            expiry_date__gte=today,
            quantity__gt=0
        ).exclude(
            status__in=['Заблокирован', 'Списан', 'Отгружен']
        ).order_by('expiry_date')

        serializer = self.get_serializer(valid_batches, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def ship(self, request, pk=None):
        batch = self.get_object()
        today = date.today()

        if batch.expiry_date and batch.expiry_date < today:
            batch.status = 'Заблокирован'
            batch.save()
            return Response(
                {
                    'error': 'Отгрузка запрещена! Срок годности партии истек.',
                    'status': batch.status,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if batch.status in ['Заблокирован', 'Списан', 'Отгружен']:
            return Response(
                {'error': f'Нельзя отгрузить партию со статусом "{batch.status}".'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        batch.quantity = 0
        batch.status = 'Отгружен'
        batch.save()
        return Response(
            {'message': 'Партия успешно отгружена.', 'status': batch.status}
        )

    @action(detail=True, methods=['post'], permission_classes=[IsManagementOrReadOnly])
    def write_off(self, request, pk=None):
        batch = self.get_object()
        if batch.status == 'Списан':
            return Response(
                {'error': 'Партия уже списана.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        batch.quantity = 0
        batch.status = 'Списан'
        batch.save()
        return Response(
            {'message': 'Списание партии подтверждено.', 'status': batch.status}
        )


class SalesHistoryViewSet(viewsets.ModelViewSet):
    queryset = SalesHistory.objects.all().order_by('-sale_date')
    serializer_class = SalesHistorySerializer
    permission_classes = [IsCommercialOrManagement]

    @action(detail=False, methods=['post'])
    def upload_csv(self, request):
        csv_file = request.FILES.get('file')
        if not csv_file:
            return Response(
                {'error': 'Не передан CSV-файл в поле file.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        decoded = csv_file.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(decoded))
        objects = []
        for row in reader:
            objects.append(
                SalesHistory(
                    product_id=int(row['product_id']),
                    sale_date=row['sale_date'],
                    quantity=int(row['quantity']),
                )
            )

        SalesHistory.objects.bulk_create(objects)
        return Response({'message': 'История продаж загружена.', 'created': len(objects)})


class ForecastViewSet(viewsets.ModelViewSet):
    serializer_class = ForecastSerializer
    permission_classes = [IsCommercialOrManagement]

    def get_queryset(self):
        qs = Forecast.objects.all().order_by('target_date')
        product_id = self.request.query_params.get('product_id')
        if product_id:
            qs = qs.filter(product_id=product_id)
        return qs

    @action(detail=False, methods=['post'])
    def run(self, request):
        horizon_days = int(request.data.get('horizon_days', 14))
        sales_rows = list(SalesHistory.objects.values('product_id', 'sale_date', 'quantity'))
        if not sales_rows:
            return Response(
                {'error': 'Таблица SalesHistory пуста. Сначала загрузите историю продаж.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        df = pd.DataFrame(sales_rows)
        df['sale_date'] = pd.to_datetime(df['sale_date'])
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0).clip(lower=0)
        df = df.groupby(['product_id', 'sale_date'], as_index=False)['quantity'].sum()
        df = df.sort_values(['product_id', 'sale_date']).reset_index(drop=True)

        today = date.today()
        now = timezone.now()
        forecast_has_created = model_has_field(Forecast, 'created_at')
        rec_has_created = model_has_field(PurchaseRecommendation, 'created_at')
        results = []

        for pid in sorted(df['product_id'].unique()):
            pid = int(pid)
            model, metrics = train_and_evaluate(df, pid)
            forecast_df = predict_demand(df, pid, model, horizon_days=horizon_days)

            Forecast.objects.filter(product_id=pid, target_date__gte=today).delete()
            forecast_objects = []
            for _, row in forecast_df.iterrows():
                kwargs = {
                    'product_id': pid,
                    'target_date': row['target_date'],
                    'predicted_demand': int(row['predicted_demand']),
                    'model_version': row['model_version'],
                }
                if forecast_has_created:
                    kwargs['created_at'] = now
                forecast_objects.append(Forecast(**kwargs))
            Forecast.objects.bulk_create(forecast_objects)

            stock_agg = Batch.objects.filter(
                product_id=pid,
                expiry_date__gte=today,
                quantity__gt=0,
                status__in=['На хранении', 'Принят'],
            ).aggregate(total=Sum('quantity'))
            available_stock = int(stock_agg['total'] or 0)

            lead_time_days = 3
            latest_batch = Batch.objects.filter(product_id=pid).select_related('supplier').first()
            if latest_batch and getattr(latest_batch, 'supplier', None):
                lead_time_days = int(getattr(latest_batch.supplier, 'lead_time_days', 3) or 3)

            history_quantities = df[df['product_id'] == pid]['quantity'].tolist()
            plan = calculate_purchase_plan(
                forecast_df=forecast_df,
                history_quantities=history_quantities,
                available_stock=available_stock,
                lead_time_days=lead_time_days,
            )

            PurchaseRecommendation.objects.filter(product_id=pid, is_approved=False).delete()
            if plan['recommended_qty'] > 0:
                rec_kwargs = {
                    'product_id': pid,
                    'recommended_qty': plan['recommended_qty'],
                    'order_date': plan['order_date'],
                    'is_approved': False,
                }
                if rec_has_created:
                    rec_kwargs['created_at'] = now
                PurchaseRecommendation.objects.create(**rec_kwargs)

            results.append({
                'product_id': pid,
                'mae': metrics['mae'],
                'mape': metrics['mape'],
                'available_stock': available_stock,
                'safety_stock': plan['safety_stock'],
                'reorder_point': plan['reorder_point'],
                'recommended_qty': plan['recommended_qty'],
                'order_date': str(plan['order_date']),
            })

        return Response({'status': 'ok', 'horizon_days': horizon_days, 'results': results})


class PurchaseRecommendationViewSet(viewsets.ModelViewSet):
    queryset = PurchaseRecommendation.objects.all().order_by('-id')
    serializer_class = PurchaseRecommendationSerializer
    permission_classes = [IsCommercialOrManagement]

    @action(detail=True, methods=['post'], permission_classes=[IsManagementOrReadOnly])
    def approve(self, request, pk=None):
        recommendation = self.get_object()
        recommendation.is_approved = True
        recommendation.save()
        return Response({'message': 'Рекомендация согласована.', 'id': recommendation.id})