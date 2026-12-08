from django.contrib import admin
from django.utils.html import format_html

from .admin_forms import CompanyDetailsAdminForm, CustomerAdminForm, ProductAdminForm
from .models import (
    Category,
    CompanyDetails,
    Customer,
    Product,
    ProductInward,
    ProductInwardItem,
    ProductOutward,
    ProductOutwardItem,
    Supplier,
)

@admin.register(CompanyDetails)
class CompanyDetailsAdmin(admin.ModelAdmin):
    form = CompanyDetailsAdminForm
    fields = (
        "company_name",
        "logo",
        "logo_preview",
        "logo_crop_x",
        "logo_crop_y",
        "logo_crop_zoom",
        "signature_image",
        "signature_preview",
        "payment_qr_image",
        "payment_qr_preview",
        "address",
        "state_name",
        "gst_number",
        "phone",
        "email",
        "authorized_signatory",
        "bank_name",
        "bank_account_number",
        "bank_ifsc",
        "bank_branch",
    )
    readonly_fields = ("logo_preview", "signature_preview", "payment_qr_preview")

    class Media:
        js = ("inventory/js/image_url_preview.js",)

    @admin.display(description="Logo Preview")
    def logo_preview(self, obj):
        return format_html(
            '<div id="{}" aria-live="polite"></div>',
            "company-logo-preview",
        )

    @admin.display(description="Signature Preview")
    def signature_preview(self, obj):
        if obj and obj.signature_image_url:
            return format_html(
                '<div id="company-signature-preview"><img src="{}" alt="Company signature preview" style="max-width: 240px; max-height: 100px; object-fit: contain;"></div>',
                obj.signature_image_url,
            )
        return format_html(
            '<div id="{}" aria-live="polite"></div>',
            "company-signature-preview",
        )

    @admin.display(description="Payment QR Preview")
    def payment_qr_preview(self, obj):
        if obj and obj.payment_qr_image_url:
            return format_html(
                '<div id="company-payment-qr-preview"><img src="{}" alt="Payment QR code preview" style="max-width: 180px; max-height: 180px; object-fit: contain;"></div>',
                obj.payment_qr_image_url,
            )
        return format_html(
            '<div id="{}" aria-live="polite"></div>',
            "company-payment-qr-preview",
        )

    def has_add_permission(self, request):
        return not CompanyDetails.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    form = CustomerAdminForm
    exclude = ("contact_person",)
    list_display = ("name", "gst_number", "gst_type", "state_name", "city")
    list_filter = ("gst_type", "state_name")
    search_fields = ("name", "gst_number", "phone", "city")
    list_per_page = 50


for model in (
    Category,
):
    admin.site.register(model)

admin.site.register(Supplier)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    fields = (
        "name",
        "hsn_code",
        "gst_percent",
        "image",
        "image_preview",
        "image_crop_x",
        "image_crop_y",
        "image_crop_zoom",
        "category",
        "description",
        "unit",
        "quantity",
        "reorder_level",
        "is_active",
    )
    readonly_fields = ("image_preview",)
    list_display = (
        "name",
        "category",
        "unit",
        "gst_percent",
        "quantity",
        "reorder_level",
        "is_active",
    )

    class Media:
        js = ("inventory/js/image_url_preview.js",)

    @admin.display(description="Image Preview")
    def image_preview(self, obj):
        return format_html(
            '<div id="{}" aria-live="polite"></div>',
            "product-image-preview",
        )


class ProductInwardItemInline(admin.TabularInline):
    model = ProductInwardItem
    extra = 1
    fields = ("sr_no", "category", "product", "description", "quantity")
    readonly_fields = ("sr_no",)

    @staticmethod
    def sr_no(obj):
        if obj.pk:
            return obj.pk
        return "-"


@admin.register(ProductInward)
class ProductInwardAdmin(admin.ModelAdmin):
    list_display = ("po_number", "date", "created_at")
    fields = ("po_number", "date", "supplier", "created_at")
    readonly_fields = ("po_number", "created_at")
    inlines = (ProductInwardItemInline,)


class ProductOutwardItemInline(admin.TabularInline):
    model = ProductOutwardItem
    extra = 1
    fields = ("sr_no", "category", "product", "description", "quantity", "unit_price", "gst_percent")
    readonly_fields = ("sr_no", "gst_percent")

    @staticmethod
    def sr_no(obj):
        if obj.pk:
            return obj.pk
        return "-"


@admin.register(ProductOutward)
class ProductOutwardAdmin(admin.ModelAdmin):
    list_display = ("outward_number", "customer", "date", "created_at")
    search_fields = ("outward_number", "customer__name")
    list_filter = ("date",)
    fields = (
        "outward_number",
        "date",
        "customer",
        "company_state_name",
        "place_of_supply",
        "created_at",
    )
    readonly_fields = ("outward_number", "company_state_name", "place_of_supply", "created_at")
    inlines = (ProductOutwardItemInline,)
