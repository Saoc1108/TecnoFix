from django.db import models

class Part(models.Model):
    sku = models.CharField(max_length=60, unique=True)
    name = models.CharField(max_length=120)
    def __str__(self): return f"{self.sku} - {self.name}"

class StockMovement(models.Model):
    IN="IN"; OUT="OUT"; SCRAP="SCRAP"
    TYPES=[(IN,IN),(OUT,OUT),(SCRAP,SCRAP)]
    type = models.CharField(max_length=8, choices=TYPES)
    part = models.ForeignKey(Part, on_delete=models.PROTECT, related_name="movements")
    os_id = models.IntegerField(null=True, blank=True)
    quantity = models.IntegerField(default=1)
    date = models.DateField(auto_now_add=True)

class Attachment(models.Model):
    entity = models.CharField(max_length=40)      # e.g., "stock_movement"
    entity_id = models.IntegerField()
    url = models.CharField(max_length=255)        # relative path under MEDIA
    mime = models.CharField(max_length=80)
    uploaded_at = models.DateTimeField(auto_now_add=True)
