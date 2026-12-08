from django.shortcuts import render

# Create your views here.
from django.contrib.auth.models import User
from django.db.models import F, Sum
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Customer, Product, Supplier
from .serializers import (
    CategorySerializer,
    CustomerSerializer,
    ProductSerializer,
    SupplierSerializer,
    UserSerializer,
)


class OwnedModelViewSet(viewsets.ModelViewSet):
    permission_classes = (permissions.IsAuthenticated,)

    def perform_create(self, serializer):
        model_fields = {field.name for field in serializer.Meta.model._meta.fields}
        if "created_by" in model_fields:
            serializer.save(created_by=self.request.user)
        else:
            serializer.save()


class CategoryViewSet(OwnedModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CustomerViewSet(OwnedModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class SupplierViewSet(OwnedModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer


class ProductViewSet(OwnedModelViewSet):
    queryset = Product.objects.select_related("category").all()
    serializer_class = ProductSerializer

    @action(detail=False, methods=("get",))
    def low_stock(self, request):
        products = self.get_queryset().filter(quantity__lte=F("reorder_level"))
        return Response(self.get_serializer(products, many=True).data)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class ReportViewSet(viewsets.ViewSet):
    permission_classes = (permissions.IsAuthenticated,)

    def list(self, request):
        return Response({
            "products": Product.objects.filter(is_active=True).count(),
            "low_stock_products": Product.objects.filter(
                is_active=True, quantity__lte=F("reorder_level")
            ).count(),
            "total_stock_units": Product.objects.filter(is_active=True).aggregate(
                total=Sum("quantity")
            )["total"] or 0,
            "customers": Customer.objects.count(),
        })
