from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse

from .models import Product, ProductInward, ProductOutward
from .movement_forms import (
    InwardForm,
    InwardItemFormSet,
    OutwardForm,
    OutwardItemFormSet,
)


def _movement_page(request, *, inward):
    document_form_class = InwardForm if inward else OutwardForm
    item_formset_class = InwardItemFormSet if inward else OutwardItemFormSet
    title = "Inward Entry" if inward else "Outward Entry"
    description = (
        "Record stock received from a supplier."
        if inward
        else "Record stock issued to a customer."
    )
    form = document_form_class(request.POST or None)
    category_id = request.POST.get("category") if inward and request.method == "POST" else None
    formset_kwargs = {"prefix": "items"}
    if inward:
        formset_kwargs["category_id"] = category_id
    formset = item_formset_class(request.POST or None, **formset_kwargs)

    if request.method == "POST" and form.is_valid() and formset.is_valid():
        with transaction.atomic():
            document = form.save()
            formset.instance = document
            formset.save()
        messages.success(request, f"{title} {document} was saved successfully.")
        return redirect("ledger")

    return render(
        request,
        "inventory/movement_form.html",
        {
            "form": form,
            "formset": formset,
            "title": title,
            "description": description,
            "is_inward": inward,
            "direction": "inward" if inward else "outward",
            "product_category_map": {
                str(product_id): category_id
                for product_id, category_id in Product.objects.filter(is_active=True)
                .values_list("pk", "category_id")
            },
        },
    )


@login_required
def movement(request):
    direction = (
        request.POST.get("direction")
        if request.method == "POST"
        else request.GET.get("direction", "inward")
    )
    if direction not in {"inward", "outward"}:
        raise Http404("Unknown stock movement direction.")
    return _movement_page(request, inward=direction == "inward")


@login_required
def inward(request):
    if request.method == "GET":
        return redirect(f"{reverse('movement')}?direction=inward")
    return _movement_page(request, inward=True)


@login_required
def outward(request):
    if request.method == "GET":
        return redirect(f"{reverse('movement')}?direction=outward")
    return _movement_page(request, inward=False)
