from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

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


class CompanyDetailsTests(TestCase):
    def test_company_admin_shows_logo_preview_below_logo_field(self):
        admin_user = get_user_model().objects.create_superuser(
            username="company-admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:inventory_companydetails_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="id_logo"')
        self.assertContains(response, 'id="company-logo-preview"')
        self.assertContains(response, 'id="id_logo_crop_x"')
        self.assertContains(response, 'id="id_logo_crop_y"')
        self.assertContains(response, 'id="id_logo_crop_zoom"')
        self.assertContains(response, 'id="id_signature_image"')
        self.assertContains(response, 'id="company-signature-preview"')
        self.assertContains(response, 'id="id_payment_qr_image"')
        self.assertContains(response, 'id="company-payment-qr-preview"')
        self.assertContains(response, 'id="id_bank_name"')
        self.assertContains(response, 'id="id_bank_account_number"')
        self.assertContains(response, 'id="id_bank_ifsc"')
        self.assertContains(response, 'id="id_authorized_signatory"')
        self.assertContains(response, 'type="range"')
        self.assertContains(response, "inventory/js/image_url_preview.js")

    def test_product_admin_shows_image_preview_below_image_field(self):
        admin_user = get_user_model().objects.create_superuser(
            username="product-admin",
            email="product-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:inventory_product_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="id_image"')
        self.assertContains(response, 'id="product-image-preview"')
        self.assertContains(response, 'id="id_image_crop_x"')
        self.assertContains(response, 'id="id_image_crop_y"')
        self.assertContains(response, 'id="id_image_crop_zoom"')
        self.assertContains(response, 'type="range"')
        self.assertContains(response, "inventory/js/image_url_preview.js")

    def test_company_details_can_be_created_and_edited(self):
        company = CompanyDetails.objects.create(
            company_name="My Company",
            address="123 Main Street",
            gst_number="27ABCDE1234F1Z5",
            state_name="Maharashtra",
            phone="9876543210",
            email="office@example.com",
        )

        company.company_name = "Updated Company"
        company.save()
        company.refresh_from_db()

        self.assertEqual(company.company_name, "Updated Company")
        self.assertEqual(company.state_name, "Maharashtra")
        self.assertEqual(company.logo_crop_position, "50% 50%")
        self.assertEqual(str(company), "Updated Company")
        self.assertIn("Maharashtra", dict(Customer._meta.get_field("state_name").choices))

    def test_company_admin_renders_saved_signature_image_preview(self):
        admin_user = get_user_model().objects.create_superuser(
            username="signature-admin",
            email="signature-admin@example.com",
            password="test-password",
        )
        company = CompanyDetails.objects.create(
            company_name="Signature Company",
            signature_image="https://example.com/signature.png",
            payment_qr_image="https://example.com/payment-qr.png",
        )
        self.client.force_login(admin_user)

        response = self.client.get(
            reverse("admin:inventory_companydetails_change", args=(company.pk,))
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="company-signature-preview"')
        self.assertContains(response, 'src="https://example.com/signature.png"')
        self.assertContains(response, 'id="company-payment-qr-preview"')
        self.assertContains(response, 'src="https://example.com/payment-qr.png"')

    def test_state_choices_match_the_supplied_gst_state_list(self):
        self.assertEqual(len(CompanyDetails.STATE_NAME_CHOICES), 38)
        self.assertIn(
            ("Andhra Pradesh (New)", "Andhra Pradesh (New)"),
            CompanyDetails.STATE_NAME_CHOICES,
        )
        self.assertIn(
            (
                "Dadra & Nagar Haveli and Daman & Diu",
                "Dadra & Nagar Haveli and Daman & Diu",
            ),
            CompanyDetails.STATE_NAME_CHOICES,
        )

    def test_company_logo_drive_link_is_converted_to_display_url(self):
        company = CompanyDetails(
            logo="https://drive.google.com/file/d/company-logo-id/view?usp=sharing"
        )

        self.assertEqual(
            company.logo_url,
            "https://drive.google.com/thumbnail?id=company-logo-id&sz=w200",
        )

    def test_company_signature_drive_link_is_converted_to_display_url(self):
        company = CompanyDetails(
            signature_image=(
                "https://drive.google.com/file/d/company-signature-id/view?usp=sharing"
            )
        )

        self.assertEqual(
            company.signature_image_url,
            "https://drive.google.com/thumbnail?id=company-signature-id&sz=w200",
        )

    def test_company_payment_qr_drive_link_is_converted_to_display_url(self):
        company = CompanyDetails(
            payment_qr_image=(
                "https://drive.google.com/file/d/company-payment-qr-id/view?usp=sharing"
            )
        )

        self.assertEqual(
            company.payment_qr_image_url,
            "https://drive.google.com/thumbnail?id=company-payment-qr-id&sz=w200",
        )


class SupplierAdminTests(TestCase):
    def test_supplier_admin_includes_gst_number_input(self):
        admin_user = get_user_model().objects.create_superuser(
            username="supplier-admin",
            email="supplier-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:inventory_supplier_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="id_gst_number"')
        self.assertContains(response, "GST Number")

    def test_supplier_gst_number_is_saved(self):
        supplier = Supplier.objects.create(
            name="GST Supplier",
            gst_number="27ABCDE1234F1Z5",
        )

        supplier.refresh_from_db()
        self.assertEqual(supplier.gst_number, "27ABCDE1234F1Z5")


class CustomerAdminTests(TestCase):
    def test_customer_admin_includes_place_of_supply_state(self):
        admin_user = get_user_model().objects.create_superuser(
            username="customer-admin",
            email="customer-admin@example.com",
            password="test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:inventory_customer_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="id_state_name"')
        self.assertContains(response, "State Name")
        for field in ("gst_type", "city", "pincode", "state_code"):
            self.assertContains(response, f'id="id_{field}"')
        self.assertNotContains(response, 'id="id_source_id"')
        self.assertNotContains(response, 'id="id_contact_person"')


class DocumentNumberTests(TestCase):
    def test_product_gst_percent_choices_and_default(self):
        category = Category.objects.create(name="GST Category")
        product = Product.objects.create(name="GST Product", category=category)

        self.assertEqual(product.gst_percent, 5)
        self.assertEqual(
            Product.GST_PERCENT_CHOICES,
            ((5, "5%"), (18, "18%")),
        )

    def test_product_crop_position_is_saved_and_formatted(self):
        category = Category.objects.create(name="Crop Category")
        product = Product.objects.create(
            name="Crop Product",
            category=category,
            image_crop_x=25,
            image_crop_y=70,
            image_crop_zoom=150,
        )

        self.assertEqual(product.image_crop_position, "25% 70%")
        self.assertEqual(product.image_crop_zoom, 150)

    def test_inward_number_is_generated(self):
        inward = ProductInward.objects.create()

        self.assertEqual(inward.po_number, f"INW-{inward.pk:05d}")

    def test_outward_number_is_generated(self):
        outward = ProductOutward.objects.create()

        self.assertEqual(outward.outward_number, f"OUT-{outward.pk:05d}")

    def test_existing_numbers_are_preserved(self):
        inward = ProductInward.objects.create(po_number="PO-2026-001")
        outward = ProductOutward.objects.create(outward_number="DEL-2026-001")

        inward.save()
        outward.save()

        self.assertEqual(inward.po_number, "PO-2026-001")
        self.assertEqual(outward.outward_number, "DEL-2026-001")


class MovementPageTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="movement-user", password="test-password"
        )
        self.category = Category.objects.create(name="Hardware")
        self.product = Product.objects.create(
            name="Widget", category=self.category, quantity=10
        )
        self.supplier = Supplier.objects.create(name="Supplier")
        self.customer = Customer.objects.create(name="Customer")
        self.client.force_login(self.user)

    def test_combined_movement_page_starts_with_one_inward_row(self):
        response = self.client.get(reverse("movement"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Inward Entry")
        self.assertContains(response, 'id="movement-inward" type="radio"')
        self.assertContains(response, 'id="movement-outward" type="radio"')
        self.assertContains(response, 'name="direction" value="inward"')
        self.assertContains(response, 'name="items-TOTAL_FORMS" value="1"')
        self.assertContains(response, "Description")
        self.assertContains(response, 'id="id_category"')
        self.assertContains(response, '<textarea name="items-0-description"')
        self.assertContains(response, '<input type="hidden" name="items-0-category"')
        self.assertContains(response, "Add another item")

    def test_combined_movement_page_can_switch_to_outward(self):
        response = self.client.get(reverse("movement"), {"direction": "outward"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Outward Entry")
        self.assertContains(response, 'name="direction" value="outward"')
        self.assertContains(response, 'name="items-TOTAL_FORMS" value="1"')
        self.assertContains(response, "Rate per unit")
        self.assertContains(response, '<textarea name="items-0-description"')
        self.assertContains(response, "Customer")
        self.assertNotContains(response, "Supplier")

    def test_outward_rate_is_saved_and_invoice_uses_snapshot_tax_states(self):
        CompanyDetails.objects.create(
            company_name="Invoice Company",
            state_name="Maharashtra",
        )
        self.customer.state_name = "Maharashtra"
        self.customer.save()
        self.product.gst_percent = 18
        self.product.save()

        response = self.client.post(
            reverse("movement"),
            {
                "direction": "outward",
                "date": "2026-11-08",
                "customer": self.customer.pk,
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": self.product.pk,
                "items-0-description": "Manual sale description",
                "items-0-quantity": "2",
                "items-0-unit_price": "3.05",
            },
        )

        self.assertRedirects(response, reverse("ledger"))
        first_document = ProductOutward.objects.get()
        first_item = first_document.items.get()
        self.assertEqual(first_item.unit_price, Decimal("3.05"))
        self.assertEqual(first_item.description, "Manual sale description")
        self.assertEqual(first_item.gst_percent, 18)
        self.assertEqual(first_document.company_state_name, "Maharashtra")
        self.assertEqual(first_document.place_of_supply, "Maharashtra")

        self.customer.state_name = "Gujarat"
        self.customer.save()
        local_bill = self.client.get(
            reverse("ledger_bill", args=("outward", first_document.pk))
        )
        self.assertContains(local_bill, "CGST % / Amount")
        self.assertContains(local_bill, "Manual sale description")
        self.assertContains(local_bill, "SGST % / Amount")
        self.assertContains(local_bill, "9% /")
        self.assertContains(local_bill, "7.20")

        second_document = ProductOutward.objects.create(customer=self.customer)
        ProductOutwardItem.objects.create(
            outward=second_document,
            category=self.category,
            product=self.product,
            quantity=1,
            unit_price=Decimal("3.05"),
        )
        ProductOutward.objects.filter(pk=second_document.pk).update(
            place_of_supply=""
        )
        interstate_bill = self.client.get(
            reverse("ledger_bill", args=("outward", second_document.pk))
        )
        self.assertNotContains(interstate_bill, "Place of Supply")
        self.assertContains(interstate_bill, "Gujarat")
        self.assertContains(interstate_bill, "IGST % / Amount")
        self.assertContains(interstate_bill, "18% /")
        self.assertContains(interstate_bill, "3.60")

    def test_not_applicable_customer_state_does_not_assume_interstate_tax(self):
        CompanyDetails.objects.create(
            company_name="Invoice Company",
            state_name="Maharashtra",
        )
        self.customer.state_name = "Not Applicable"
        self.customer.save()
        self.product.gst_percent = 18
        self.product.save()
        document = ProductOutward.objects.create(customer=self.customer)
        ProductOutwardItem.objects.create(
            outward=document,
            category=self.category,
            product=self.product,
            quantity=1,
            unit_price=Decimal("3.05"),
        )

        response = self.client.get(
            reverse("ledger_bill", args=("outward", document.pk))
        )

        self.assertContains(response, "Not Applicable")
        self.assertContains(response, "GST Amount")
        self.assertNotContains(response, "IGST % / Amount")

    def test_combined_movement_page_rejects_unknown_direction(self):
        response = self.client.get(reverse("movement"), {"direction": "unknown"})

        self.assertEqual(response.status_code, 404)

    def test_combined_inward_entry_saves_stock(self):
        response = self.client.post(
            reverse("movement"),
            {
                "direction": "inward",
                "date": "2026-11-08",
                "supplier": self.supplier.pk,
                "category": self.category.pk,
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": self.product.pk,
                "items-0-description": "Manual inward description",
                "items-0-quantity": "3",
            },
        )

        self.assertRedirects(response, reverse("ledger"))
        self.assertEqual(
            ProductInwardItem.objects.get().description,
            "Manual inward description",
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 13)

    def test_legacy_entry_urls_redirect_to_combined_page(self):
        self.assertRedirects(
            self.client.get(reverse("inward")),
            f"{reverse('movement')}?direction=inward",
        )
        self.assertRedirects(
            self.client.get(reverse("outward")),
            f"{reverse('movement')}?direction=outward",
        )

    def test_inward_entry_increases_stock(self):
        response = self.client.post(
            reverse("inward"),
            {
                "date": "2026-11-08",
                "supplier": self.supplier.pk,
                "category": self.category.pk,
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": self.product.pk,
                "items-0-quantity": "4",
            },
        )

        self.assertRedirects(response, reverse("ledger"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 14)

    def test_inward_entry_rejects_product_outside_selected_category(self):
        other_category = Category.objects.create(name="Other hardware")
        other_product = Product.objects.create(
            name="Other widget",
            category=other_category,
            quantity=5,
        )

        response = self.client.post(
            reverse("movement"),
            {
                "direction": "inward",
                "date": "2026-11-08",
                "supplier": self.supplier.pk,
                "category": self.category.pk,
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": other_product.pk,
                "items-0-quantity": "1",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(ProductInward.objects.exists())
        other_product.refresh_from_db()
        self.assertEqual(other_product.quantity, 5)

    def test_outward_entry_rejects_insufficient_stock(self):
        response = self.client.post(
            reverse("outward"),
            {
                "date": "2026-11-08",
                "customer": self.customer.pk,
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": self.product.pk,
                "items-0-quantity": "11",
                "items-0-unit_price": "3.05",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Only 10 units are available")
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_combined_duplicate_products_cannot_exceed_stock(self):
        response = self.client.post(
            reverse("outward"),
            {
                "date": "2026-11-08",
                "customer": self.customer.pk,
                "items-TOTAL_FORMS": "2",
                "items-INITIAL_FORMS": "0",
                "items-MIN_NUM_FORMS": "1",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-category": self.category.pk,
                "items-0-product": self.product.pk,
                "items-0-quantity": "6",
                "items-0-unit_price": "3.05",
                "items-1-category": self.category.pk,
                "items-1-product": self.product.pk,
                "items-1-quantity": "5",
                "items-1-unit_price": "3.05",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "combined outward quantity is 11")
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)

    def test_edit_inward_item_updates_stock_delta(self):
        inward = ProductInward.objects.create(supplier=self.supplier)
        item = ProductInwardItem.objects.create(
            inward=inward, category=self.category, product=self.product, quantity=4
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 14)

        item.quantity = 7
        item.save()

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 17)

    def test_delete_outward_item_restores_stock(self):
        outward = ProductOutward.objects.create(customer=self.customer)
        item = ProductOutwardItem.objects.create(
            outward=outward, category=self.category, product=self.product, quantity=4
        )
        self.assertEqual(item.gst_percent, self.product.gst_percent)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 6)

        item.delete()

        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 10)


class AccessAndStockPageTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Hardware")
        self.product = Product.objects.create(
            name="Widget",
            category=self.category,
            quantity=3,
            reorder_level=5,
        )

    def test_stock_and_ledger_require_login(self):
        self.assertRedirects(
            self.client.get(reverse("stock")),
            f"{reverse('login')}?next={reverse('stock')}",
        )
        self.assertRedirects(
            self.client.get(reverse("ledger")),
            f"{reverse('login')}?next={reverse('ledger')}",
        )

    def test_other_pages_use_one_stock_movement_navigation_button(self):
        user = get_user_model().objects.create_user(
            username="navigation-user", password="test-password"
        )
        self.client.force_login(user)

        for page_name in ("dashboard", "stock", "ledger"):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'href="/movement/"')
                self.assertNotContains(response, 'href="/inward/"')
                self.assertNotContains(response, 'href="/outward/"')

    def test_ledger_shows_only_date_type_and_reference_for_both_directions(self):
        user = get_user_model().objects.create_user(
            username="ledger-user", password="test-password"
        )
        self.client.force_login(user)
        CompanyDetails.objects.create(
            company_name="Ledger Company",
            address="123 Warehouse Road",
            gst_number="27ABCDE1234F1Z5",
            state_name="Maharashtra",
            phone="0201234567",
            email="company@example.com",
            authorized_signatory="Authorized Person",
            signature_image="https://example.com/company-signature.png",
            payment_qr_image="https://example.com/payment-qr.png",
            bank_name="Ledger Bank",
            bank_account_number="1234567890",
            bank_ifsc="ABCD0123456",
            bank_branch="Central Branch",
        )
        supplier = Supplier.objects.create(name="Ledger Supplier")
        customer = Customer.objects.create(
            name="Ledger Customer",
            gst_number="27XYZAB1234C1Z5",
            state_name="Maharashtra",
            email="customer@example.com",
            phone="0207654321",
            billing_address="Customer Billing Road",
            shipping_address="Customer Shipping Road",
        )
        inward = ProductInward.objects.create(
            date="2026-11-08",
            po_number="PO-000001",
            supplier=supplier,
        )
        ProductInwardItem.objects.create(
            inward=inward,
            category=self.category,
            product=self.product,
            quantity=1,
        )
        ProductInwardItem.objects.create(
            inward=inward,
            category=self.category,
            product=self.product,
            quantity=1,
        )
        latest_inward = ProductInward.objects.create(
            date="2026-11-10",
            po_number="PO-000002",
            supplier=supplier,
        )
        ProductInwardItem.objects.create(
            inward=latest_inward,
            category=self.category,
            product=self.product,
            quantity=1,
        )
        outward = ProductOutward.objects.create(
            date="2026-11-09",
            outward_number="OUT-000001",
            customer=customer,
        )
        self.product.gst_percent = 18
        self.product.save()
        ProductOutwardItem.objects.create(
            outward=outward,
            category=self.category,
            product=self.product,
            quantity=1,
            unit_price="3.05",
        )
        ProductOutwardItem.objects.create(
            outward=outward,
            category=self.category,
            product=self.product,
            quantity=1,
            unit_price="3.05",
        )

        response = self.client.get(reverse("ledger"))

        self.assertEqual(response.status_code, 200)
        table_html = response.content.decode().split("<table>", 1)[1].split(
            "</table>", 1
        )[0]
        self.assertEqual(table_html.count("<th>"), 6)
        self.assertIn("<th>Date</th>", table_html)
        self.assertIn("<th>Type</th>", table_html)
        self.assertIn("<th>Reference</th>", table_html)
        self.assertIn("<th>Customer Name</th>", table_html)
        self.assertIn("<th>Product Count</th>", table_html)
        self.assertIn("<th>Bill</th>", table_html)
        self.assertEqual(table_html.count("<td>1</td>"), 3)
        self.assertIn("Inward", table_html)
        self.assertIn("Outward", table_html)
        self.assertIn("PO-000002", table_html)
        self.assertIn("PO-000001", table_html)
        self.assertIn("OUT-000001", table_html)
        self.assertEqual(table_html.count("PO-000002"), 1)
        self.assertEqual(table_html.count("PO-000001"), 1)
        self.assertEqual(table_html.count("OUT-000001"), 1)
        self.assertLess(
            table_html.index("PO-000002"),
            table_html.index("PO-000001"),
        )
        self.assertLess(
            table_html.index("PO-000001"),
            table_html.index("OUT-000001"),
        )
        self.assertNotIn("Widget", table_html)
        self.assertNotIn("Ledger Supplier", table_html)
        self.assertEqual(table_html.count("Ledger Customer"), 1)

        display_date_search = self.client.get(
            reverse("ledger"),
            {"search": "08 Nov 2026"},
        )
        self.assertContains(display_date_search, "PO-000001")
        self.assertNotContains(display_date_search, "OUT-000001")
        iso_date_search = self.client.get(
            reverse("ledger"),
            {"search": "2026-11-09"},
        )
        self.assertContains(iso_date_search, "OUT-000001")
        self.assertNotContains(iso_date_search, "PO-000001")

        inward_url = reverse("ledger_bill", args=("inward", inward.pk))
        outward_url = reverse("ledger_bill", args=("outward", outward.pk))
        self.assertContains(response, f'href="{inward_url}"')
        self.assertContains(response, f'href="{outward_url}?document_type=quotation"')
        self.assertContains(
            response,
            f'href="{outward_url}?document_type=proforma_invoice"',
        )
        self.assertContains(response, f'href="{outward_url}?document_type=tax_invoice"')
        self.assertContains(response, "Purchase Order")
        self.assertNotContains(response, "Show Bill")

        inward_bill = self.client.get(inward_url)
        self.assertEqual(inward_bill.status_code, 200)
        self.assertContains(inward_bill, "Purchase Order")
        self.assertContains(inward_bill, "PO-000001")
        self.assertContains(inward_bill, "Ledger Supplier")
        self.assertContains(inward_bill, "Ledger Company")
        self.assertContains(inward_bill, "27ABCDE1234F1Z5")
        self.assertContains(inward_bill, "Widget")
        self.assertContains(inward_bill, "Print Purchase Order")
        self.assertContains(inward_bill, "window.print()")

        outward_bill = self.client.get(outward_url)
        self.assertEqual(outward_bill.status_code, 200)
        self.assertContains(outward_bill, "Tax Invoice")
        self.assertContains(outward_bill, "OUT-000001")
        self.assertNotContains(outward_bill, "Document Type")
        self.assertNotContains(outward_bill, "Place of Supply")
        self.assertContains(outward_bill, "Ledger Customer")
        self.assertContains(outward_bill, "Ledger Company")
        self.assertContains(outward_bill, "27ABCDE1234F1Z5")
        self.assertContains(outward_bill, "27XYZAB1234C1Z5")
        self.assertContains(outward_bill, "Customer Billing Road")
        self.assertContains(outward_bill, "Customer Shipping Road")
        self.assertContains(outward_bill, "customer@example.com")
        self.assertContains(outward_bill, "Widget")
        self.assertContains(outward_bill, "यह Delivery Note केवल माल डिलीवरी के लिए है")
        self.assertContains(outward_bill, "यह Tax Invoice नहीं है")
        self.assertContains(outward_bill, "डिलीवरी के समय माल जांच लें")
        self.assertContains(outward_bill, "24 घंटे बाद कोई शिकायत मान्य नहीं होगी")
        self.assertContains(outward_bill, "CGST")
        self.assertContains(outward_bill, "SGST")
        self.assertContains(outward_bill, "7.20")
        self.assertContains(outward_bill, "Ledger Bank")
        self.assertContains(outward_bill, "1234567890")
        self.assertContains(outward_bill, "ABCD0123456")
        self.assertContains(outward_bill, "Authorized Person")
        self.assertContains(
            outward_bill,
            'src="https://example.com/company-signature.png"',
        )
        self.assertContains(outward_bill, "Scan to Pay")
        self.assertContains(
            outward_bill,
            'src="https://example.com/payment-qr.png"',
        )
        bill_html = outward_bill.content.decode()
        self.assertLess(
            bill_html.index("<strong>Authorized Person</strong>"),
            bill_html.index('src="https://example.com/company-signature.png"'),
        )
        self.assertLess(
            bill_html.index('src="https://example.com/company-signature.png"'),
            bill_html.index("<span>Authorized Signatory</span>"),
        )
        self.assertContains(outward_bill, "Print Tax Invoice")
        self.assertContains(outward_bill, "window.print()")

        quotation = self.client.get(f"{outward_url}?document_type=quotation")
        self.assertEqual(quotation.status_code, 200)
        self.assertContains(quotation, "Quotation")
        self.assertContains(quotation, "Print Quotation")
        self.assertContains(quotation, "Prices valid for 7 days")
        self.assertContains(quotation, "रेट 7 दिन के लिए मान्य")
        self.assertContains(quotation, "GST &amp; transport extra")
        self.assertContains(quotation, "GST और ट्रांसपोर्ट अलग से")
        self.assertContains(quotation, "No return after sale")
        self.assertContains(quotation, "बिक्री के बाद माल वापस नहीं लिया जाएगा")
        self.assertNotContains(quotation, "<h2>Declaration</h2>")

        proforma = self.client.get(f"{outward_url}?document_type=proforma_invoice")
        self.assertEqual(proforma.status_code, 200)
        self.assertContains(proforma, "Proforma Invoice")
        self.assertContains(proforma, "Print Proforma Invoice")
        self.assertContains(
            proforma,
            "यह Proforma Invoice केवल payment collection के लिए है",
        )
        self.assertContains(proforma, "यह Tax Invoice नहीं है")
        self.assertContains(
            proforma,
            "Prices valid for 7 days | GST extra | No return after sale",
        )

        invalid_document = self.client.get(
            f"{outward_url}?document_type=unknown"
        )
        self.assertEqual(invalid_document.status_code, 404)

    def test_stock_search_and_status_summary(self):
        user = get_user_model().objects.create_user(
            username="stock-user", password="test-password"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("stock"), {"search": "Wid"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Widget")
        self.assertContains(response, "Low stock")
        self.assertEqual(response.context["low_stock_count"], 1)

    def test_stock_thumbnail_uses_saved_crop_position(self):
        self.product.image = "https://example.com/product.png"
        self.product.image_crop_x = 25
        self.product.image_crop_y = 70
        self.product.image_crop_zoom = 150
        self.product.save()
        user = get_user_model().objects.create_user(
            username="crop-user", password="test-password"
        )
        self.client.force_login(user)

        response = self.client.get(reverse("stock"))

        self.assertContains(
            response,
            'data-crop-x="25" data-crop-y="70" data-crop-zoom="150"',
        )
        self.assertContains(response, "inventory/js/stock_image_crop.js")

    def test_dashboard_requires_login_and_renders_metrics(self):
        self.assertRedirects(
            self.client.get(reverse("dashboard")),
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

        user = get_user_model().objects.create_user(
            username="dashboard-user", password="test-password"
        )
        self.client.force_login(user)
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Analytics Dashboard")
        self.assertContains(response, "Low stock")
        self.assertContains(response, "Recent stock movements")
        self.assertEqual(response.context["active_product_count"], 1)
