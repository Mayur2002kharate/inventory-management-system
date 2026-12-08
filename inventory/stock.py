from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .models import Category, Product


@login_required
def stock(request):
    categories = Category.objects.order_by("name")
    selected_category = request.GET.get("category", "")
    search = request.GET.get("search", "").strip()
    products = Product.objects.select_related("category").filter(is_active=True)
    if selected_category:
        products = products.filter(category_id=selected_category)
    if search:
        products = products.filter(
            Q(name__icontains=search)
            | Q(hsn_code__icontains=search)
            | Q(category__name__icontains=search)
        )
    products = products.order_by("name")
    low_stock_count = sum(
        1 for product in products if product.quantity > 0 and product.quantity <= product.reorder_level
    )
    out_of_stock_count = sum(1 for product in products if product.quantity == 0)
    paginator = Paginator(products, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "inventory/stock.html",
        {
            "products": page_obj,
            "page_obj": page_obj,
            "product_count": paginator.count,
            "low_stock_count": low_stock_count,
            "out_of_stock_count": out_of_stock_count,
            "categories": categories,
            "selected_category": selected_category,
            "search": search,
        },
    )
