from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import (
    CharField,
    Count,
    Exists,
    F,
    OuterRef,
    Q,
    Value,
    When,
    Case,
)
from django.db.models.functions import Cast, Coalesce, Concat
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import (
    CompanyDetails,
    Customer,
    ProductInward,
    ProductInwardItem,
    ProductOutward,
    ProductOutwardItem,
)

OUTWARD_DOCUMENT_TYPES = {
    "quotation": "Quotation",
    "proforma_invoice": "Proforma Invoice",
    "tax_invoice": "Tax Invoice",
}


@login_required
def ledger(request):
    customers = Customer.objects.order_by("name")
    selected_customer = request.GET.get("customer", "")
    selected_type = request.GET.get("type", "all")
    search = request.GET.get("search", "").strip()
    outward_documents = ProductOutward.objects.annotate(
        date_search=Cast("date", output_field=CharField())
    ).filter(Exists(ProductOutwardItem.objects.filter(outward_id=OuterRef("pk"))))
    if selected_customer:
        outward_documents = outward_documents.filter(customer_id=selected_customer)
    inward_documents = ProductInward.objects.annotate(
        date_search=Cast("date", output_field=CharField())
    ).filter(Exists(ProductInwardItem.objects.filter(inward_id=OuterRef("pk"))))
    if search:
        date_search = Q(date_search__icontains=search)
        try:
            display_date = datetime.strptime(search, "%d %b %Y").date()
        except ValueError:
            pass
        else:
            date_search |= Q(date=display_date)
        outward_documents = outward_documents.filter(
            date_search
            | Q(outward_number__icontains=search)
            | Q(customer__name__icontains=search)
            | Q(
                Exists(
                    ProductOutwardItem.objects.filter(
                        outward_id=OuterRef("pk"),
                        product__name__icontains=search,
                    )
                )
            )
        )
        inward_documents = inward_documents.filter(
            date_search
            | Q(po_number__icontains=search)
            | Q(supplier__name__icontains=search)
            | Q(
                Exists(
                    ProductInwardItem.objects.filter(
                        inward_id=OuterRef("pk"),
                        product__name__icontains=search,
                    )
                )
            )
        )

    if search:
        outward_count = outward_documents.count()
        inward_count = inward_documents.count()
    else:
        outward_items = ProductOutwardItem.objects.all()
        if selected_customer:
            outward_items = outward_items.filter(outward__customer_id=selected_customer)
        outward_count = outward_items.values("outward_id").distinct().count()
        inward_count = (
            ProductInwardItem.objects.values("inward_id").distinct().count()
        )

    outward_keys = (
        outward_documents.order_by()
        .values("date", "pk")
        .annotate(
            direction=Value("outward", output_field=CharField()),
            document_id=F("pk"),
        )
        .values("date", "direction", "document_id")
    )
    inward_keys = (
        inward_documents.order_by()
        .values("date", "pk")
        .annotate(
            direction=Value("inward", output_field=CharField()),
            document_id=F("pk"),
        )
        .values("date", "direction", "document_id")
    )
    if selected_type == "inward":
        total_count = inward_count
        entry_keys = inward_keys.order_by("-document_id", "direction", "-date")
    elif selected_type == "outward":
        total_count = outward_count
        entry_keys = outward_keys.order_by("-document_id", "direction", "-date")
    else:
        total_count = outward_count + inward_count
        entry_keys = outward_keys.union(inward_keys, all=True).order_by(
            "-document_id", "direction", "-date"
        )

    paginator = Paginator(range(total_count), 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    start = (page_obj.number - 1) * paginator.per_page
    keys = list(entry_keys[start : start + paginator.per_page])
    outward_ids = [key["document_id"] for key in keys if key["direction"] == "outward"]
    inward_ids = [key["document_id"] for key in keys if key["direction"] == "inward"]

    outward_entries = {}
    if outward_ids:
        for entry in (
            ProductOutward.objects.filter(pk__in=outward_ids)
            .annotate(
                type=Value("Outward", output_field=CharField()),
                reference=Case(
                    When(
                        outward_number="",
                        then=Concat(Value("Outward "), Cast("pk", CharField())),
                    ),
                    default=F("outward_number"),
                    output_field=CharField(),
                ),
                party=Coalesce("customer__name", Value("—"), output_field=CharField()),
                product_count=Count("items__product", distinct=True),
                direction=Value("outward", output_field=CharField()),
                document_id=F("pk"),
            )
            .values("date", "type", "reference", "party", "product_count", "direction", "document_id")
        ):
            outward_entries[entry["document_id"]] = entry

    inward_entries = {}
    if inward_ids:
        for entry in (
            ProductInward.objects.filter(pk__in=inward_ids)
            .annotate(
                type=Value("Inward", output_field=CharField()),
                reference=Case(
                    When(
                        po_number="",
                        then=Concat(Value("Inward "), Cast("pk", CharField())),
                    ),
                    default=F("po_number"),
                    output_field=CharField(),
                ),
                party=Coalesce("supplier__name", Value("—"), output_field=CharField()),
                product_count=Count("items__product", distinct=True),
                direction=Value("inward", output_field=CharField()),
                document_id=F("pk"),
            )
            .values("date", "type", "reference", "party", "product_count", "direction", "document_id")
        ):
            inward_entries[entry["document_id"]] = entry

    page_obj.object_list = [
        outward_entries[key["document_id"]]
        if key["direction"] == "outward"
        else inward_entries[key["document_id"]]
        for key in keys
    ]
    return render(
        request,
        "inventory/ledger.html",
        {
            "entries": page_obj,
            "page_obj": page_obj,
            "customers": customers,
            "selected_customer": selected_customer,
            "selected_type": selected_type,
            "search": search,
        },
    )


@login_required
def ledger_bill(request, direction, document_id):
    if direction == "inward":
        document = get_object_or_404(
            ProductInward.objects.select_related("supplier").prefetch_related(
                "items__product", "items__category"
            ),
            pk=document_id,
        )
        bill_type = "Inward"
        reference = document.po_number or f"Inward {document.pk}"
        party_label = "Supplier"
        party = document.supplier
        document_type = "inward"
        document_title = "Purchase Order"
    elif direction == "outward":
        document = get_object_or_404(
            ProductOutward.objects.select_related("customer").prefetch_related(
                "items__product", "items__category"
            ),
            pk=document_id,
        )
        bill_type = "Outward"
        reference = document.outward_number or f"Outward {document.pk}"
        party_label = "Customer"
        party = document.customer
        document_type = request.GET.get("document_type", "tax_invoice")
        if document_type not in OUTWARD_DOCUMENT_TYPES:
            raise Http404("Unknown outward document type.")
        document_title = OUTWARD_DOCUMENT_TYPES[document_type]
    else:
        raise Http404("Unknown stock movement direction.")

    company_details = CompanyDetails.objects.first()
    items = list(document.items.all())
    invoice_totals = None
    tax_mode = "GST"
    place_of_supply = ""
    if bill_type == "Outward":
        seller_state = document.company_state_name or (
            company_details.state_name if company_details else ""
        )
        place_of_supply = document.place_of_supply or (
            party.state_name if party else ""
        )
        if seller_state and place_of_supply and place_of_supply != "Not Applicable":
            tax_mode = (
                "CGST/SGST"
                if seller_state == place_of_supply
                else "IGST"
            )

        amounts_complete = bool(items)
        taxable_total = Decimal("0.00")
        cgst_total = Decimal("0.00")
        sgst_total = Decimal("0.00")
        igst_total = Decimal("0.00")
        for item in items:
            item.taxable_amount = None
            item.cgst_amount = None
            item.sgst_amount = None
            item.igst_amount = None
            item.cgst_percent = None
            item.sgst_percent = None
            item.igst_percent = None
            item.line_total = None
            if item.unit_price is None or item.gst_percent is None:
                amounts_complete = False
                continue

            item.taxable_amount = (item.unit_price * item.quantity).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            gst_amount = (
                item.taxable_amount * Decimal(item.gst_percent) / Decimal("100")
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if tax_mode == "CGST/SGST":
                item.cgst_percent = (Decimal(item.gst_percent) / 2).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                item.sgst_percent = item.cgst_percent
                item.cgst_amount = (gst_amount / 2).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                item.sgst_amount = gst_amount - item.cgst_amount
                cgst_total += item.cgst_amount
                sgst_total += item.sgst_amount
            elif tax_mode == "IGST":
                item.igst_percent = Decimal(item.gst_percent)
                item.igst_amount = gst_amount
                igst_total += item.igst_amount
            else:
                item.igst_percent = Decimal(item.gst_percent)
                item.igst_amount = gst_amount
                igst_total += item.igst_amount
            taxable_total += item.taxable_amount
            item.line_total = item.taxable_amount + gst_amount

        if amounts_complete:
            invoice_totals = {
                "taxable": taxable_total,
                "cgst": cgst_total,
                "sgst": sgst_total,
                "igst": igst_total,
                "grand_total": taxable_total + cgst_total + sgst_total + igst_total,
            }

    return render(
        request,
        "inventory/ledger_bill.html",
        {
            "bill_type": bill_type,
            "date": document.date,
            "reference": reference,
            "party_label": party_label,
            "party": party,
            "document_type": document_type,
            "document_title": document_title,
            "company_details": company_details,
            "items": items,
            "tax_mode": tax_mode,
            "place_of_supply": place_of_supply,
            "invoice_totals": invoice_totals,
        },
    )
