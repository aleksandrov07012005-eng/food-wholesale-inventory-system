from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsManagementOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        if request.method in SAFE_METHODS:
            return True
        return user.groups.filter(name='Руководитель').exists()


class IsWarehouseOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        if request.method in SAFE_METHODS:
            return True
        return user.groups.filter(name__in=['Складской персонал', 'Руководитель']).exists()


class IsCommercialOrManagement(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        if request.method in SAFE_METHODS:
            return True
        return user.groups.filter(name__in=['Сотрудник коммерческого отдела', 'Руководитель']).exists()