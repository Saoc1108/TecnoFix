from datetime import date
from django.views import View
from django.utils import timezone
from django.http import JsonResponse
from django.db import transaction
from django.db.models import Exists, OuterRef
from django.core.paginator import Paginator, EmptyPage
from apps.accounts.decorators import role_required
from apps.common.audit import log_change
from .models import ServiceOrder, OSAssignment, OSStatusHistory
from .forms import AssignOSForm, ReturnOSForm, CreateOSForm
from django.utils.decorators import method_decorator
from apps.accounts.decorators import role_required


ABANDONMENT_DAYS = 365

@method_decorator(role_required("Admin", "Supervisor"), name="dispatch")
class CreateOSView(View):

    def get(self, request):
        # Renderiza formulario demo
        return JsonResponse({"ok": True, "message": "GET /os-create/ (form placeholder)"})

    def post(self, request):
        try:
            folio = request.POST.get("folio")
            device_id = request.POST.get("device_id")
            customer_failure = request.POST.get("customer_failure")
            initial_diagnostic = request.POST.get("initial_diagnostic")
            date_in = request.POST.get("date_in")
            reception_signed_at = request.POST.get("reception_signed_at")

            if not all([folio, device_id, customer_failure, initial_diagnostic, date_in]):
                return JsonResponse({"ok": False, "error": "missing_fields"}, status=400)

            ServiceOrder.objects.create(
                folio=folio,
                device_id=device_id,
                customer_failure=customer_failure,
                initial_diagnostic=initial_diagnostic,
                date_in=date.fromisoformat(date_in),
                reception_signed_at=date.fromisoformat(reception_signed_at)
                if reception_signed_at else None,
                current_status="Received",
            )

            return JsonResponse({"ok": True, "message": "OS created successfully"})
        except Exception as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=500)

@method_decorator(role_required("Admin","Supervisor"), name="post")
class AssignOSView(View):
    @role_required("Admin","Supervisor")
    @transaction.atomic
    def post(self, request):
        form = AssignOSForm(request.POST)
        if not form.is_valid(): return JsonResponse({"ok":False,"errors":form.errors}, status=400)
        os_obj, tech = form.os, form.tech
        OSAssignment.objects.create(os=os_obj, technician=tech, assigned_at=timezone.now().date())
        os_obj.current_status = ServiceOrder.DIAGNOSING; os_obj.save(update_fields=["current_status"])
        OSStatusHistory.objects.create(os=os_obj, status=os_obj.current_status, user_id=request.user.id)
        log_change("ServiceOrder", os_obj.id, "ASSIGNED", request.user, {"technician_id": tech.id})
        return JsonResponse({"ok":True,"os_id":os_obj.id,"technician_id":tech.id})

@method_decorator(role_required("Admin","Supervisor"), name="post")
class ReturnOSView(View):
    @role_required("Admin","Supervisor")
    @transaction.atomic
    def post(self, request):
        form = ReturnOSForm(request.POST)
        if not form.is_valid(): return JsonResponse({"ok":False,"errors":form.errors}, status=400)
        os_obj = form.os
        latest = OSAssignment.objects.filter(os=os_obj, closed_at__isnull=True).order_by("-assigned_at").first()
        if latest:
            latest.closed_at = timezone.now().date(); latest.save(update_fields=["closed_at"])
        os_obj.current_status = ServiceOrder.READY; os_obj.save(update_fields=["current_status"])
        OSStatusHistory.objects.create(os=os_obj, status=os_obj.current_status, user_id=request.user.id, note=form.cleaned_data.get("note",""))
        log_change("ServiceOrder", os_obj.id, "RETURNED", request.user, {})
        return JsonResponse({"ok":True,"os_id":os_obj.id,"status":os_obj.current_status})

@method_decorator(role_required("Admin","Supervisor","Technician","Auditor"), name="get")
class OrdersQueryView(View):
    @role_required("Admin","Supervisor","Technician","Auditor")
    def get(self, request):
        q = ServiceOrder.objects.select_related("device","device__customer")
        prof = getattr(request.user, "profile", None)
        if prof and prof.role == "Technician" and prof.technician_id:
            assigned = OSAssignment.objects.filter(os=OuterRef("pk"), technician_id=prof.technician_id)
            q = q.annotate(_has=Exists(assigned)).filter(_has=True)
        folio = request.GET.get("folio"); status = request.GET.get("status")
        date_from = request.GET.get("date_from"); date_to = request.GET.get("date_to")
        if folio: q = q.filter(folio__icontains=folio)
        if status: q = q.filter(current_status=status)
        if date_from: q = q.filter(date_in__gte=date_from)
        if date_to: q = q.filter(date_in__lte=date_to)

        try: page = int(request.GET.get("page","1"))
        except ValueError: page = 1
        try: page_size = int(request.GET.get("page_size","50"))
        except ValueError: page_size = 50
        page_size = max(1, min(200, page_size))

        paginator = Paginator(q.order_by("-date_in","-id"), page_size)
        try: page_obj = paginator.page(page)
        except EmptyPage: page_obj = paginator.page(paginator.num_pages)
        items = [{
            "id": o.id, "folio": o.folio, "status": o.current_status,
            "date_in": o.date_in.isoformat(),
            "reception_signed_at": o.reception_signed_at.isoformat() if o.reception_signed_at else "",
            "customer": o.device.customer.name,
            "device": f"{o.device.brand} {o.device.model}",
        } for o in page_obj.object_list]
        return JsonResponse({
            "ok":True,"page":page_obj.number,"page_size":page_size,"count":paginator.count,"num_pages":paginator.num_pages,
            "has_next":page_obj.has_next(),"has_prev":page_obj.has_previous(),"results":items
        })

@method_decorator(role_required("Admin","Supervisor","Auditor"), name="get")
class EligibleForAbandonmentView(View):
    @role_required("Admin","Supervisor","Auditor")
    def get(self, request):
        today = date.today()
        q = ServiceOrder.objects.select_related("device","device__customer").exclude(
            current_status__in=[ServiceOrder.DELIVERED, ServiceOrder.ABANDONED]
        )
        brand = request.GET.get("brand"); tech_id = request.GET.get("technician_id")
        if brand: q = q.filter(device__brand__icontains=brand)
        if tech_id: q = q.filter(assignments__technician_id=tech_id)
        records = []
        for o in q.iterator():
            ref = o.reception_signed_at or o.date_in
            days = (today - ref).days
            if days >= 365:
                records.append({{
                    "id": o.id, "folio": o.folio, "ref_date": ref.isoformat(),
                    "days_since_ref": days, "status": o.current_status,
                    "customer": o.device.customer.name, "device": f"{o.device.brand} {o.device.model}",
                }})
        try: page = int(request.GET.get("page","1"))
        except ValueError: page = 1
        try: page_size = int(request.GET.get("page_size","50"))
        except ValueError: page_size = 50
        page_size = max(1, min(200, page_size))
        total=len(records); num_pages=(total+page_size-1)//page_size or 1
        page=max(1,min(page,num_pages)); start=(page-1)*page_size; end=start+page_size
        return JsonResponse({{
            "ok":True,"page":page,"page_size":page_size,"count":total,"num_pages":num_pages,
            "has_next":page<num_pages,"has_prev":page>1,"results":records[start:end]
        }})

@method_decorator(role_required("Admin","Supervisor"), name="post")
class MarkAbandonedView(View):
    @role_required("Admin","Supervisor")
    @transaction.atomic
    def post(self, request):
        try:
            os_id = int(request.POST.get("os_id","0"))
        except ValueError:
            return JsonResponse({"ok":False,"error":"bad_params"}, status=400)
        note = request.POST.get("note","")
        try:
            o = ServiceOrder.objects.get(id=os_id)
        except ServiceOrder.DoesNotExist:
            return JsonResponse({"ok":False,"error":"not_found"}, status=404)
        ref = o.reception_signed_at or o.date_in
        if (date.today() - ref).days < ABANDONMENT_DAYS:
            return JsonResponse({"ok":False,"error":"not_due"}, status=400)
        if o.current_status in [ServiceOrder.DELIVERED, ServiceOrder.ABANDONED]:
            return JsonResponse({"ok":False,"error":"invalid_state"}, status=400)
        # close open assignment
        latest = OSAssignment.objects.filter(os=o, closed_at__isnull=True).order_by("-assigned_at").first()
        if latest:
            latest.closed_at = timezone.now().date()
            latest.save(update_fields=["closed_at"])
        o.current_status = ServiceOrder.ABANDONED; o.save(update_fields=["current_status"])
        OSStatusHistory.objects.create(os=o, status=o.current_status, user_id=request.user.id, note=note or "Abandoned")
        log_change("ServiceOrder", o.id, "ABANDONED", request.user, {"note": note})
        return JsonResponse({"ok":True,"os_id":o.id,"status":o.current_status})
