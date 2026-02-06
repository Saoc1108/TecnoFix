from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from apps.services.models import ServiceOrder
from apps.inventory.models import Attachment, StockMovement

class Command(BaseCommand):
    help = "Purge terminal OS and evidence according to retention policy"
    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--verbose", action="store_true")

    def handle(self, *args, **opts):
        today = timezone.now().date()
        # OS retention
        months = int(getattr(settings, "RETENTION_OS_CLOSED_MONTHS", 18))
        cutoff_os = today - relativedelta(months=months)
        qs_os = ServiceOrder.objects.filter(current_status__in=["Delivered","Abandoned"], date_in__lte=cutoff_os)
        # Evidence retention
        months_e = int(getattr(settings, "RETENTION_EVIDENCE_MERMA_MONTHS", 24))
        cutoff_ev = today - relativedelta(months=months_e)
        qs_mov = StockMovement.objects.filter(type="SCRAP", date__lte=cutoff_ev)
        qs_att = Attachment.objects.filter(entity="stock_movement", entity_id__in=qs_mov.values_list("id", flat=True))

        self.stdout.write(f"OS to purge: {qs_os.count()} (cutoff {cutoff_os})")
        self.stdout.write(f"SCRAP evidence to purge: {qs_att.count()} (cutoff {cutoff_ev})")

        if not opts["dry_run"]:
            qs_att.delete()
            qs_os.delete()
            self.stdout.write("Purged.")
        else:
            self.stdout.write("Dry-run: no deletions executed.")
