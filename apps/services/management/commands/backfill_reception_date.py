from django.core.management.base import BaseCommand
from apps.services.models import ServiceOrder

class Command(BaseCommand):
    help = "Backfill reception_signed_at using date_in when missing"
    def handle(self, *args, **opts):
        qs = ServiceOrder.objects.filter(reception_signed_at__isnull=True)
        self.stdout.write(f"Backfilling {qs.count()} orders...")
        for o in qs.iterator():
            o.reception_signed_at = o.date_in
            o.save(update_fields=["reception_signed_at"])
        self.stdout.write("Done.")
