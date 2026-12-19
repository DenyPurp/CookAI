from django.db import migrations


def rename_molochka_to_molochnyi(apps, schema_editor):
    Product = apps.get_model('CookAI', 'Product')
    Product.objects.filter(category='молочка').update(category='молочный')


class Migration(migrations.Migration):

    dependencies = [
        ('CookAI', '0005_recipe'),
    ]

    operations = [
        migrations.RunPython(
            rename_molochka_to_molochnyi,
            migrations.RunPython.noop,
        ),
    ]
