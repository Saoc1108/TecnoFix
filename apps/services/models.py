from django.db import models

class Customer(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    rut = models.CharField(max_length=20)
    def __str__(self): return self.name

class Device(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="devices")
    brand = models.CharField(max_length=60)
    model = models.CharField(max_length=80)
    serial_number = models.CharField(max_length=80)
    def __str__(self): return f"{self.brand} {self.model} ({self.serial_number})"

class ServiceOrder(models.Model):
    RECEIVED="Received"; DIAGNOSING="Diagnosing"; REPAIRING="Repairing"
    READY="Ready for pickup"; DELIVERED="Delivered"; ABANDONED="Abandoned"
    STATUS_CHOICES = [(RECEIVED,RECEIVED),(DIAGNOSING,DIAGNOSING),(REPAIRING,REPAIRING),(READY,READY),(DELIVERED,DELIVERED),(ABANDONED,ABANDONED)]
    folio = models.CharField(max_length=40, unique=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="orders")
    customer_failure = models.CharField(max_length=200)
    initial_diagnostic = models.CharField(max_length=200)
    current_status = models.CharField(max_length=32, choices=STATUS_CHOICES, default=RECEIVED)
    date_in = models.DateField()
    reception_signed_at = models.DateField(null=True, blank=True)
    def __str__(self): return f"OS {self.folio}"

class OSStatusHistory(models.Model):
    os = models.ForeignKey(ServiceOrder, on_delete=models.CASCADE, related_name="status_history")
    status = models.CharField(max_length=32)
    user_id = models.IntegerField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)

class Technician(models.Model):
    rut = models.CharField(max_length=20)
    name = models.CharField(max_length=120)
    status = models.CharField(max_length=16, default="ACTIVE")
    def __str__(self): return self.name

class OSAssignment(models.Model):
    os = models.ForeignKey(ServiceOrder, on_delete=models.CASCADE, related_name="assignments")
    technician = models.ForeignKey(Technician, on_delete=models.PROTECT, related_name="assignments")
    assigned_at = models.DateField()
    closed_at = models.DateField(null=True, blank=True)
