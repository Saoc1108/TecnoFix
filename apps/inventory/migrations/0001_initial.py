from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Part",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("sku", models.CharField(max_length=60, unique=True)),
                ("name", models.CharField(max_length=120)),
            ],
        ),
        migrations.CreateModel(
            name="StockMovement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("type", models.CharField(choices=[("IN","IN"),("OUT","OUT"),("SCRAP","SCRAP")], max_length=8)),
                ("os_id", models.IntegerField(blank=True, null=True)),
                ("quantity", models.IntegerField(default=1)),
                ("date", models.DateField(auto_now_add=True)),
                ("part", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="movements", to="inventory.part")),
            ],
        ),
        migrations.CreateModel(
            name="Attachment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("entity", models.CharField(max_length=40)),
                ("entity_id", models.IntegerField()),
                ("url", models.CharField(max_length=255)),
                ("mime", models.CharField(max_length=80)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
