# apps/services/admin.py

from django.contrib import admin
from .models import (
    Customer,
    Device,
    ServiceOrder,
    Technician,
    OSAssignment,
    OSStatusHistory,
)

# =========================
# Inlines para la ServiceOrder
# =========================

class OSAssignmentInline(admin.TabularInline):
    model = OSAssignment
    extra = 0
    readonly_fields = ("technician", "assigned_at", "closed_at")
    can_delete = False

class OSStatusHistoryInline(admin.TabularInline):
    model = OSStatusHistory
    extra = 0
    readonly_fields = ("status", "timestamp", "note")
    can_delete = False

# =========================
# Mixin: experiencia de técnico en admin
#  - Técnicos: solo lectura
#  - Filtra a "lo propio" según technician_id
# =========================

class TechnicianReadonlyMixin:
    def _user_role_and_tid(self, request):
        try:
            prof = request.user.profile
            return getattr(prof, "role", None), getattr(prof, "technician_id", None)
        except Exception:
            return None, None

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        role, tech_id = self._user_role_and_tid(request)

        if role == "Technician":
            # Filtrado por modelo
            if self.model is ServiceOrder:
                # Órdenes con asignaciones del técnico
                return qs.filter(osassignment__technician_id=tech_id).distinct()
            if self.model is OSAssignment:
                return qs.filter(technician_id=tech_id)
            if self.model is Device:
                # Devices vinculados a órdenes del técnico
                return qs.filter(serviceorder__osassignment__technician_id=tech_id).distinct()
            if self.model is Customer:
                # Clientes vinculados a órdenes del técnico
                return qs.filter(device__serviceorder__osassignment__technician_id=tech_id).distinct()

        return qs

    # Solo lectura para técnicos
    def has_add_permission(self, request):
        role, _ = self._user_role_and_tid(request)
        if role == "Technician":
            return False
        return super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        role, _ = self._user_role_and_tid(request)
        if role == "Technician":
            return False
        return super().has_change_permission(request, obj=obj)

    def has_delete_permission(self, request, obj=None):
        role, _ = self._user_role_and_tid(request)
        if role == "Technician":
            return False
        return super().has_delete_permission(request, obj=obj)

# =========================
# Admins
# =========================

@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ("id", "rut", "name", "status")
    search_fields = ("name", "rut")
    list_filter = ("status",)

@admin.register(Customer)
class CustomerAdmin(TechnicianReadonlyMixin, admin.ModelAdmin):
    list_display = ("id", "name", "email", "phone", "rut")
    search_fields = ("name", "email", "rut")

@admin.register(Device)
class DeviceAdmin(TechnicianReadonlyMixin, admin.ModelAdmin):
    list_display = ("id", "customer", "brand", "model", "serial_number")
    search_fields = ("serial_number", "brand", "model", "customer__name")
    list_filter = ("brand",)

@admin.register(ServiceOrder)
class ServiceOrderAdmin(TechnicianReadonlyMixin, admin.ModelAdmin):
    list_display = ("id", "folio", "device", "current_status", "date_in", "reception_signed_at")
    search_fields = ("folio", "device__serial_number", "device__customer__name")
    list_filter = ("current_status", "date_in")
    inlines = [OSAssignmentInline, OSStatusHistoryInline]

@admin.register(OSAssignment)
class OSAssignmentAdmin(TechnicianReadonlyMixin, admin.ModelAdmin):
    list_display = ("id", "os", "technician", "assigned_at", "closed_at")
    list_filter = ("assigned_at", "closed_at")
    search_fields = ("os__folio", "technician__name")

@admin.register(OSStatusHistory)
class OSStatusHistoryAdmin(TechnicianReadonlyMixin, admin.ModelAdmin):
    list_display = ("id", "os", "status", "timestamp", "note")
    list_filter = ("status", "timestamp")
    search_fields = ("os__folio", "note")
