from django.db import models, transaction

# Create your models here.
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from urllib.parse import parse_qs, urlparse


def _image_url_for_display(url):
    if not url:
        return ""
    parsed = urlparse(url)
    if parsed.netloc in {"drive.google.com", "www.drive.google.com"}:
        parts = parsed.path.strip("/").split("/")
        if len(parts) >= 3 and parts[0] == "file" and parts[1] == "d":
            return f"https://drive.google.com/thumbnail?id={parts[2]}&sz=w200"
        file_id = parse_qs(parsed.query).get("id", [None])[0]
        if file_id:
            return f"https://drive.google.com/thumbnail?id={file_id}&sz=w200"
    return url


class CompanyDetails(models.Model):
    STATE_NAME_CHOICES = (
        ("Andaman and Nicobar Islands", "Andaman and Nicobar Islands"),
        ("Andhra Pradesh", "Andhra Pradesh"),
        ("Andhra Pradesh (New)", "Andhra Pradesh (New)"),
        ("Arunachal Pradesh", "Arunachal Pradesh"),
        ("Assam", "Assam"),
        ("Bihar", "Bihar"),
        ("Chandigarh", "Chandigarh"),
        ("Chattisgarh", "Chattisgarh"),
        ("Dadra and Nagar Haveli", "Dadra and Nagar Haveli"),
        (
            "Dadra & Nagar Haveli and Daman & Diu",
            "Dadra & Nagar Haveli and Daman & Diu",
        ),
        ("Daman and Diu", "Daman and Diu"),
        ("Delhi", "Delhi"),
        ("Goa", "Goa"),
        ("Gujarat", "Gujarat"),
        ("Haryana", "Haryana"),
        ("Himachal Pradesh", "Himachal Pradesh"),
        ("Jammu and Kashmir", "Jammu and Kashmir"),
        ("Jharkhand", "Jharkhand"),
        ("Karnataka", "Karnataka"),
        ("Kerala", "Kerala"),
        ("Lakshadweep Islands", "Lakshadweep Islands"),
        ("Madhya Pradesh", "Madhya Pradesh"),
        ("Maharashtra", "Maharashtra"),
        ("Manipur", "Manipur"),
        ("Meghalaya", "Meghalaya"),
        ("Mizoram", "Mizoram"),
        ("Nagaland", "Nagaland"),
        ("Odisha", "Odisha"),
        ("Pondicherry", "Pondicherry"),
        ("Punjab", "Punjab"),
        ("Rajasthan", "Rajasthan"),
        ("Sikkim", "Sikkim"),
        ("Tamil Nadu", "Tamil Nadu"),
        ("Telangana", "Telangana"),
        ("Tripura", "Tripura"),
        ("Uttar Pradesh", "Uttar Pradesh"),
        ("Uttarakhand", "Uttarakhand"),
        ("West Bengal", "West Bengal"),
    )

    company_name = models.CharField("Company Name", max_length=200, blank=True)
    address = models.TextField("Address", blank=True)
    gst_number = models.CharField("GST Number", max_length=15, blank=True)
    state_name = models.CharField(
        "State Name",
        max_length=100,
        choices=STATE_NAME_CHOICES,
        blank=True,
    )
    phone = models.CharField("Phone", max_length=30, blank=True)
    email = models.EmailField("Email", blank=True)
    authorized_signatory = models.CharField(
        "Authorized Signatory",
        max_length=150,
        blank=True,
    )
    bank_name = models.CharField("Bank Name", max_length=150, blank=True)
    bank_account_number = models.CharField("Bank Account Number", max_length=40, blank=True)
    bank_ifsc = models.CharField("Bank IFSC", max_length=11, blank=True)
    bank_branch = models.CharField("Bank Branch", max_length=150, blank=True)
    logo = models.URLField(
        "Company Logo",
        blank=True,
        help_text="Paste a public image URL or Google Drive image link.",
    )
    signature_image = models.URLField(
        "Signature Image URL",
        blank=True,
        help_text="Paste a public image URL or Google Drive image link.",
    )
    payment_qr_image = models.URLField(
        "Payment QR Code Image URL",
        blank=True,
        help_text="Paste a public QR image URL or Google Drive image link.",
    )
    logo_crop_x = models.PositiveSmallIntegerField(
        "Logo Crop Horizontal",
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Adjust left/right framing; 50 is centered.",
    )
    logo_crop_y = models.PositiveSmallIntegerField(
        "Logo Crop Vertical",
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Adjust top/bottom framing; 50 is centered.",
    )
    logo_crop_zoom = models.PositiveSmallIntegerField(
        "Logo Zoom",
        default=100,
        validators=[MinValueValidator(50), MaxValueValidator(300)],
        help_text="50% zooms out; 100% is the default; 300% is maximum zoom.",
    )

    class Meta:
        verbose_name = "Company Details"
        verbose_name_plural = "Company Details"

    def __str__(self):
        return self.company_name or "Company Details"

    @property
    def logo_url(self):
        return _image_url_for_display(self.logo)

    @property
    def signature_image_url(self):
        return _image_url_for_display(self.signature_image)

    @property
    def payment_qr_image_url(self):
        return _image_url_for_display(self.payment_qr_image)

    @property
    def logo_crop_position(self):
        return f"{self.logo_crop_x}% {self.logo_crop_y}%"


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=150)
    gst_number = models.CharField("GST Number", max_length=15, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Customer(models.Model):
    STATE_NAME_CHOICES = CompanyDetails.STATE_NAME_CHOICES + (
        ("Not Applicable", "Not Applicable"),
    )

    name = models.CharField("Customer Name", max_length=150)
    contact_person = models.CharField("Contact Person", max_length=150, blank=True)
    gst_number = models.CharField("GST Number", max_length=15, blank=True)
    gst_type = models.CharField("GST Type", max_length=30, blank=True)
    state_name = models.CharField(
        "State Name",
        max_length=100,
        choices=STATE_NAME_CHOICES,
        blank=True,
    )
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField("City", max_length=100, blank=True)
    pincode = models.CharField("Pincode", max_length=10, blank=True)
    state_code = models.CharField("State Code", max_length=5, blank=True)
    billing_address = models.TextField("Billing Address", blank=True)
    shipping_address = models.TextField("Shipping Address", blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    GST_PERCENT_CHOICES = (
        (5, "5%"),
        (18, "18%"),
    )

    name = models.CharField(max_length=150)
    hsn_code = models.CharField("HSN Code", max_length=8, blank=True)
    gst_percent = models.PositiveSmallIntegerField(
        "GST Percent",
        choices=GST_PERCENT_CHOICES,
        default=5,
    )
    image = models.URLField(
        blank=True,
        null=True,
        help_text="Paste a public image URL or Google Drive image link.",
    )
    image_crop_x = models.PositiveSmallIntegerField(
        "Image Crop Horizontal",
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Adjust left/right framing; 50 is centered.",
    )
    image_crop_y = models.PositiveSmallIntegerField(
        "Image Crop Vertical",
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Adjust top/bottom framing; 50 is centered.",
    )
    image_crop_zoom = models.PositiveSmallIntegerField(
        "Image Zoom",
        default=100,
        validators=[MinValueValidator(50), MaxValueValidator(300)],
        help_text="50% zooms out; 100% is the default; 300% is maximum zoom.",
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    unit = models.CharField(
        max_length=30,
        default="PCS",
        help_text="Enter any unit, such as PCS, rolls, kg, cartons, dozen, or pairs.",
    )
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        return _image_url_for_display(self.image)

    @property
    def image_crop_position(self):
        return f"{self.image_crop_x}% {self.image_crop_y}%"


class ProductInward(models.Model):
    date = models.DateField(default=timezone.localdate)
    po_number = models.CharField("PO Number", max_length=100, blank=True)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, null=True, blank=True, related_name="inward_documents"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.po_number:
            self.po_number = f"INW-{self.pk:05d}"
            super().save(update_fields=("po_number",))

    def __str__(self):
        return self.po_number or f"Inward {self.pk}"


class ProductInwardItem(models.Model):
    inward = models.ForeignKey(ProductInward, on_delete=models.CASCADE, related_name="items")
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    description = models.TextField("Description", blank=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.product_id and self.category_id and self.product.category_id != self.category_id:
            raise ValidationError({"category": "Select the category assigned to this product."})

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        with transaction.atomic():
            old_product_id = None
            old_quantity = 0
            if not is_new:
                old = (
                    ProductInwardItem.objects.select_for_update()
                    .only("product_id", "quantity")
                    .get(pk=self.pk)
                )
                old_product_id = old.product_id
                old_quantity = old.quantity

            product_ids = {pid for pid in (old_product_id, self.product_id) if pid}
            locked_products = {
                product.pk: product
                for product in Product.objects.select_for_update().filter(pk__in=product_ids)
            }
            super().save(*args, **kwargs)
            if is_new:
                Product.objects.filter(pk=self.product_id).update(
                    quantity=models.F("quantity") + self.quantity
                )
            elif old_product_id != self.product_id:
                if old_product_id:
                    Product.objects.filter(pk=old_product_id).update(
                        quantity=models.F("quantity") - old_quantity
                    )
                Product.objects.filter(pk=self.product_id).update(
                    quantity=models.F("quantity") + self.quantity
                )
            elif old_quantity != self.quantity:
                Product.objects.filter(pk=self.product_id).update(
                    quantity=models.F("quantity") - old_quantity + self.quantity
                )

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            product = Product.objects.select_for_update().get(pk=self.product_id)
            if product.quantity < self.quantity:
                from django.core.exceptions import ValidationError

                raise ValidationError(
                    f"Cannot delete this inward item because {self.quantity} units were already consumed."
                )
            product.quantity -= self.quantity
            product.save(update_fields=("quantity",))
            return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} - {self.quantity} inward"


class ProductOutward(models.Model):
    date = models.DateField(default=timezone.localdate)
    outward_number = models.CharField("Outward Number", max_length=100, blank=True)
    company_state_name = models.CharField(
        "Seller State at Issue",
        max_length=100,
        choices=CompanyDetails.STATE_NAME_CHOICES,
        blank=True,
    )
    place_of_supply = models.CharField(
        "Place of Supply",
        max_length=100,
        choices=CompanyDetails.STATE_NAME_CHOICES,
        blank=True,
    )
    customer = models.ForeignKey(
        Customer, on_delete=models.PROTECT, null=True, blank=True, related_name="outward_documents"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self._state.adding:
            company_details = CompanyDetails.objects.first()
            if company_details:
                self.company_state_name = company_details.state_name
            if self.customer_id:
                self.place_of_supply = Customer.objects.only("state_name").get(
                    pk=self.customer_id
                ).state_name
        super().save(*args, **kwargs)
        if not self.outward_number:
            self.outward_number = f"OUT-{self.pk:05d}"
            super().save(update_fields=("outward_number",))

    def __str__(self):
        return self.outward_number or f"Outward {self.pk}"


class ProductOutwardItem(models.Model):
    outward = models.ForeignKey(ProductOutward, on_delete=models.CASCADE, related_name="items")
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    description = models.TextField("Description", blank=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        "Rate per unit",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    gst_percent = models.PositiveSmallIntegerField(
        "GST Percent",
        choices=Product.GST_PERCENT_CHOICES,
        null=True,
        blank=True,
    )

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.product_id and self.category_id and self.product.category_id != self.category_id:
            raise ValidationError({"category": "Select the category assigned to this product."})
        if self.product_id and self.quantity > self.product.quantity:
            raise ValidationError(
                {"quantity": f"Only {self.product.quantity} units are available for this product."}
            )

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        with transaction.atomic():
            old_product_id = None
            old_quantity = 0
            if not is_new:
                old = (
                    ProductOutwardItem.objects.select_for_update()
                    .only("product_id", "quantity")
                    .get(pk=self.pk)
                )
                old_product_id = old.product_id
                old_quantity = old.quantity
            if self.gst_percent is None or (
                not is_new and old_product_id != self.product_id
            ):
                self.gst_percent = Product.objects.only("gst_percent").get(
                    pk=self.product_id
                ).gst_percent

            resulting_quantities = {}
            product_ids = {pid for pid in (old_product_id, self.product_id) if pid}
            locked_products = {
                product.pk: product
                for product in Product.objects.select_for_update().filter(pk__in=product_ids)
            }
            for product_id in product_ids:
                resulting_quantities[product_id] = locked_products[product_id].quantity
            if old_product_id:
                resulting_quantities[old_product_id] += old_quantity
            resulting_quantities[self.product_id] -= self.quantity
            if resulting_quantities[self.product_id] < 0:
                raise ValidationError(
                    {"quantity": f"Only {resulting_quantities[self.product_id] + self.quantity} units are available for this product."}
                )

            super().save(*args, **kwargs)
            for product_id, quantity in resulting_quantities.items():
                Product.objects.filter(pk=product_id).update(quantity=quantity)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            product = Product.objects.select_for_update().get(pk=self.product_id)
            product.quantity += self.quantity
            product.save(update_fields=("quantity",))
            return super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} - {self.quantity} outward"
