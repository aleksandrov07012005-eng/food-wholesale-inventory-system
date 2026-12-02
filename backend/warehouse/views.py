from datetime import date
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Product, Batch
from .serializers import ProductSerializer, BatchSerializer
from .permissions import IsManagementOrReadOnly, IsWarehouseOrReadOnly


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsManagementOrReadOnly]


class BatchViewSet(viewsets.ModelViewSet):
    queryset = Batch.objects.all().order_by('expiry_date')
    serializer_class = BatchSerializer
    permission_classes = [IsWarehouseOrReadOnly]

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
                    'error': 'Отгрузка запрещена! Срок годности партии истёк.',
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