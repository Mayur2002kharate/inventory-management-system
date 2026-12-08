from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta

from .models import (
    Category,
    Customer,
    Product,
    ProductInwardItem,
    ProductOutwardItem,
)


@login_required
def dashboard(request):
    active_products = Product.objects.filter(is_active=True)
    products = list(active_products.select_related("category"))
    low_stock_products = [
        product for product in products if 0 < product.quantity <= product.reorder_level
    ]
    out_of_stock_products = [product for product in products if product.quantity == 0]

    category_rows = list(
        active_products.values("category__name")
        .annotate(
            product_count=Count("id"),
            total_quantity=Sum("quantity"),
        )
        .order_by("-total_quantity", "category__name")
    )
    max_category_quantity = max(
        (row["total_quantity"] or 0 for row in category_rows),
        default=0,
    )

    inward_entries = [
        {
            "date": item.inward.date,
            "type": "Inward",
            "reference": item.inward.po_number or f"Inward {item.inward_id}",
            "product": item.product.name,
            "party": item.inward.supplier.name if item.inward.supplier else "—",
            "quantity": item.quantity,
            "unit": item.product.unit,
            "created_at": item.inward.created_at,
        }
        for item in ProductInwardItem.objects.select_related(
            "inward__supplier",
            "product",
        ).order_by("-inward__created_at")[:8]
    ]
    outward_entries = [
        {
            "date": item.outward.date,
            "type": "Outward",
            "reference": item.outward.outward_number or f"Outward {item.outward_id}",
            "product": item.product.name,
            "party": item.outward.customer.name if item.outward.customer else "—",
            "quantity": item.quantity,
            "unit": item.product.unit,
            "created_at": item.outward.created_at,
        }
        for item in ProductOutwardItem.objects.select_related(
            "outward__customer",
            "product",
        ).order_by("-outward__created_at")[:8]
    ]
    recent_entries = sorted(
        inward_entries + outward_entries,
        key=lambda entry: entry["created_at"],
        reverse=True,
    )[:10]

    today = timezone.localdate()
    inward_today = (
        ProductInwardItem.objects.filter(inward__date=today).aggregate(
            total=Sum("quantity")
        )["total"]
        or 0
    )
    outward_today = (
        ProductOutwardItem.objects.filter(outward__date=today).aggregate(
            total=Sum("quantity")
        )["total"]
        or 0
    )

    movement_trend = []
    max_daily_movement = 0
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        inward = (
            ProductInwardItem.objects.filter(inward__date=day).aggregate(
                total=Sum("quantity")
            )["total"]
            or 0
        )
        outward = (
            ProductOutwardItem.objects.filter(outward__date=day).aggregate(
                total=Sum("quantity")
            )["total"]
            or 0
        )
        movement_trend.append(
            {
                "label": day.strftime("%a"),
                "date": day,
                "inward": inward,
                "outward": outward,
            }
        )
        max_daily_movement = max(max_daily_movement, inward, outward)

    healthy_count = active_products.count() - len(low_stock_products) - len(out_of_stock_products)
    health_total = active_products.count()
    healthy_percent = round((max(healthy_count, 0) / health_total) * 100) if health_total else 0
    low_percent = round((len(low_stock_products) / health_total) * 100) if health_total else 0
    out_percent = round((len(out_of_stock_products) / health_total) * 100) if health_total else 0
    low_end_percent = min(healthy_percent + low_percent, 100)

    return render(
        request,
        "inventory/dashboard.html",
        {
            "active_product_count": active_products.count(),
            "total_units": active_products.aggregate(total=Sum("quantity"))["total"] or 0,
            "category_count": Category.objects.count(),
            "customer_count": Customer.objects.count(),
            "low_stock_count": len(low_stock_products),
            "out_of_stock_count": len(out_of_stock_products),
            "low_stock_products": low_stock_products[:8],
            "out_of_stock_products": out_of_stock_products[:8],
            "category_rows": category_rows,
            "max_category_quantity": max_category_quantity,
            "recent_entries": recent_entries,
            "inward_today": inward_today,
            "outward_today": outward_today,
            "movement_trend": movement_trend,
            "max_daily_movement": max_daily_movement,
            "healthy_count": max(healthy_count, 0),
            "healthy_percent": healthy_percent,
            "low_percent": low_percent,
            "out_percent": out_percent,
            "low_end_percent": low_end_percent,
        },
    )
