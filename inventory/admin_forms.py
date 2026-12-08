from django import forms

from .models import CompanyDetails, Customer, Product


class CompanyDetailsAdminForm(forms.ModelForm):
    class Meta:
        model = CompanyDetails
        fields = "__all__"
        widgets = {
            "logo_crop_x": forms.NumberInput(attrs={"type": "range", "min": 0, "max": 100}),
            "logo_crop_y": forms.NumberInput(attrs={"type": "range", "min": 0, "max": 100}),
            "logo_crop_zoom": forms.NumberInput(attrs={"type": "range", "min": 50, "max": 300, "step": 10}),
        }


class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"
        widgets = {
            "image_crop_x": forms.NumberInput(attrs={"type": "range", "min": 0, "max": 100}),
            "image_crop_y": forms.NumberInput(attrs={"type": "range", "min": 0, "max": 100}),
            "image_crop_zoom": forms.NumberInput(attrs={"type": "range", "min": 50, "max": 300, "step": 10}),
        }


class CustomerAdminForm(forms.ModelForm):
    shipping_same_as_billing = forms.BooleanField(
        label="Shipping address is same as billing address",
        required=False,
        widget=forms.CheckboxInput(
            attrs={
                "onchange": (
                    "const billing = document.getElementById('id_billing_address');"
                    "const shipping = document.getElementById('id_shipping_address');"
                    "if (this.checked) shipping.value = billing.value;"
                    "else shipping.value = '';"
                )
            }
        ),
    )

    class Meta:
        model = Customer
        fields = "__all__"
        widgets = {
            "billing_address": forms.Textarea(
                attrs={
                    "oninput": (
                        "const same = document.getElementById('id_shipping_same_as_billing');"
                        "if (same && same.checked) "
                        "document.getElementById('id_shipping_address').value = this.value;"
                    )
                }
            )
        }

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("shipping_same_as_billing"):
            cleaned_data["shipping_address"] = cleaned_data.get("billing_address", "")
        return cleaned_data

