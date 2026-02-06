from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Customer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=40)),
                ("rut", models.CharField(max_length=20)),
            ],
        ),
        migrations.CreateModel(
            name="Technician",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rut", models.CharField(max_length=20)),
                ("name", models.CharField(max_length=120)),
                ("status", models.CharField(default="ACTIVE", max_length=16)),
            ],
        ),
        migrations.CreateModel(
            name="Device",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("brand", models.CharField(max_length=60)),
                ("model", models.CharField(max_length=80)),
                ("serial_number", models.CharField(max_length=80)),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="devices", to="services.customer")),
            ],
        ),
        migrations.CreateModel(
            name="ServiceOrder",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("folio", models.CharField(max_length=40, unique=True)),
                ("customer_failure", models.CharField(max_length=200)),
                ("initial_diagnostic", models.CharField(max_length=200)),
                ("current_status", models.CharField(choices=[("Received","Received"),("Diagnosing","Diagnosing"),("Repairing","Repairing"),("Ready for pickup","Ready for pickup"),("Delivered","Delivered"),("Abandoned","Abandoned")], default="Received", max_length=32)),
                ("date_in", models.DateField()),
                ("reception_signed_at", models.DateField(blank=True, null=True)),
                ("device", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="orders", to="services.device")),
            ],
        ),
        migrations.CreateModel(
            name="OSAssignment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("assigned_at", models.DateField()),
                ("closed_at", models.DateField(blank=True, null=True)),
                ("os", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assignments", to="services.serviceorder")),
                ("technician", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="assignments", to="services.technician")),
            ],
        ),
        migrations.CreateModel(
            name="OSStatusHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("status", models.CharField(max_length=32)),
                ("user_id", models.IntegerField(blank=True, null=True)),
                ("timestamp", models.DateTimeField(auto_now_add=True)),
                ("note", models.TextField(blank=True)),
                ("os", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="status_history", to="services.serviceorder")),
            ],
        ),
    ]
