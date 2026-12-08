from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    CustomerViewSet,
    ProductViewSet,
    ReportViewSet,
    SupplierViewSet,
    UserViewSet,
)

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("customers", CustomerViewSet)
router.register("suppliers", SupplierViewSet)
router.register("products", ProductViewSet)
router.register("users", UserViewSet)
router.register("reports", ReportViewSet, basename="reports")

urlpatterns = router.urls
