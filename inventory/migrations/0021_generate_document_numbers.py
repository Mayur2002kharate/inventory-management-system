from django.db import migrations


def generate_document_numbers(apps, schema_editor):
    ProductInward = apps.get_model("inventory", "ProductInward")
    ProductOutward = apps.get_model("inventory", "ProductOutward")

    for inward in ProductInward.objects.filter(po_number=""):
        inward.po_number = f"INW-{inward.pk:05d}"
        inward.save(update_fields=("po_number",))

    for outward in ProductOutward.objects.filter(outward_number=""):
        outward.outward_number = f"OUT-{outward.pk:05d}"
        outward.save(update_fields=("outward_number",))


class Migration(migrations.Migration):

    dependencies = [
        ("inventory", "0020_remove_productinwarditem_supplier_and_more"),
    ]

    operations = [
        migrations.RunPython(generate_document_numbers, migrations.RunPython.noop),
    ]
