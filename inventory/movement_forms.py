from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import (
    Category,
    Product,
    ProductInward,
    ProductInwardItem,
    ProductOutward,
    ProductOutwardItem,
)


class InwardForm(forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.order_by("name"),
        label="Category",
    )

    class Meta:
        model = ProductInward
        fields = ("date", "supplier")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class OutwardForm(forms.ModelForm):
    class Meta:
        model = ProductOutward
        fields = ("date", "customer")
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class MovementItemFormMixin:
    category = forms.ModelChoiceField(
        queryset=ProductInwardItem._meta.get_field("category").remote_field.model.objects.order_by(
            "name"
        )
    )
    product = forms.ModelChoiceField(
        queryset=Product.objects.filter(is_active=True).select_related("category").order_by("name")
    )

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        product = cleaned_data.get("product")
        if category and product and product.category_id != category.id:
            raise forms.ValidationError("Select the category assigned to this product.")
        return cleaned_data


class OutwardItemBaseFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        totals = {}
        old_totals = {}
        for form in self.forms:
            if not hasattr(form, "cleaned_data") or form.cleaned_data.get("DELETE"):
                continue
            product = form.cleaned_data.get("product")
            quantity = form.cleaned_data.get("quantity")
            if product and quantity:
                totals[product.pk] = totals.get(product.pk, 0) + quantity
            if form.instance.pk and form.instance.product_id:
                old_totals[form.instance.product_id] = (
                    old_totals.get(form.instance.product_id, 0) + form.instance.quantity
                )
        for product_id, quantity in totals.items():
            product = Product.objects.get(pk=product_id)
            available = product.quantity + old_totals.get(product_id, 0)
            if quantity > available:
                raise forms.ValidationError(
                    f"{product.name} has only {available} units available; "
                    f"the combined outward quantity is {quantity}."
                )


class InwardItemBaseFormSet(BaseInlineFormSet):
    def __init__(self, *args, category_id=None, **kwargs):
        self.category_id = str(category_id) if category_id else None
        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)
        kwargs["category_id"] = self.category_id
        return kwargs

    def clean(self):
        super().clean()
        if any(self.errors):
            return

        categories = {
            form.cleaned_data["category"].pk
            for form in self.forms
            if form.cleaned_data and form.cleaned_data.get("category")
        }
        if len(categories) > 1 or (
            self.category_id and categories != {int(self.category_id)}
        ):
            raise forms.ValidationError(
                "Choose one category for all products in this inward entry."
            )


class InwardItemForm(MovementItemFormMixin, forms.ModelForm):
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        widget=forms.HiddenInput,
    )

    def __init__(self, *args, category_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        if category_id:
            self.fields["product"].queryset = self.fields["product"].queryset.filter(
                category_id=category_id
            )

    class Meta:
        model = ProductInwardItem
        fields = ("category", "product", "description", "quantity")
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}


class OutwardItemForm(MovementItemFormMixin, forms.ModelForm):
    unit_price = forms.DecimalField(
        label="Rate per unit",
        min_value=0,
        max_digits=12,
        decimal_places=2,
    )

    class Meta:
        model = ProductOutwardItem
        fields = ("category", "product", "description", "quantity", "unit_price")
        widgets = {"description": forms.Textarea(attrs={"rows": 2})}


InwardItemFormSet = inlineformset_factory(
    ProductInward,
    ProductInwardItem,
    form=InwardItemForm,
    formset=InwardItemBaseFormSet,
    fields=("category", "product", "description", "quantity"),
    extra=0,
    min_num=1,
    validate_min=True,
    can_delete=False,
)

OutwardItemFormSet = inlineformset_factory(
    ProductOutward,
    ProductOutwardItem,
    form=OutwardItemForm,
    formset=OutwardItemBaseFormSet,
    fields=("category", "product", "description", "quantity", "unit_price"),
    extra=0,
    min_num=1,
    validate_min=True,
    can_delete=False,
)
