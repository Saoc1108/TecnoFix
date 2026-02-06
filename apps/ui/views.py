from datetime import date
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.core.paginator import Paginator, EmptyPage
from apps.accounts.decorators import role_required
from apps.services.models import ServiceOrder, OSAssignment

ABANDONMENT_DAYS = 365

@method_decorator(role_required("Admin","Supervisor"), name="dispatch")
class CreateOSPage(TemplateView):
    template_name = "os_create.html"

@method_decorator(role_required("Admin","Supervisor","Auditor"), name="dispatch")
class EligibleListPage(TemplateView):
    template_name = "eligible_list.html"
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        today = date.today()
        q = ServiceOrder.objects.select_related("device","device__customer").exclude(
            current_status__in=[ServiceOrder.DELIVERED, ServiceOrder.ABANDONED]
        )
        brand = self.request.GET.get("brand")
        if brand: q = q.filter(device__brand__icontains=brand)
        tech_id = self.request.GET.get("technician_id")
        if tech_id: q = q.filter(assignments__technician_id=tech_id)

        records = []
        for o in q.iterator():
            ref = o.reception_signed_at or o.date_in
            days = (today - ref).days
            if days >= ABANDONMENT_DAYS:
                records.append({
                    "id": o.id, "folio": o.folio, "ref_date": ref, "days_since_ref": days,
                    "status": o.current_status, "customer": o.device.customer.name,
                    "device": f"{o.device.brand} {o.device.model}",
                })

        try: page = int(self.request.GET.get("page","1"))
        except ValueError: page = 1
        try: page_size = int(self.request.GET.get("page_size","50"))
        except ValueError: page_size = 50
        page_size = max(1, min(200, page_size))

        paginator = Paginator(records, page_size)
        try: page_obj = paginator.page(page)
        except EmptyPage: page_obj = paginator.page(paginator.num_pages)

        ctx.update({
            "records": page_obj.object_list,
            "page": page_obj.number, "page_size": page_size, "num_pages": paginator.num_pages,
            "has_next": page_obj.has_next(), "has_prev": page_obj.has_previous(),
        })
        prof = getattr(self.request.user, "profile", None)
        ctx["can_mark"] = bool(prof and prof.role in ("Admin","Supervisor"))
        return ctx
