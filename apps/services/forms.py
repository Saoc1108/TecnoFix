from django import forms
from datetime import date
from .models import ServiceOrder, Technician, Device

class AssignOSForm(forms.Form):
    os_id = forms.IntegerField()
    technician_id = forms.IntegerField()
    def clean(self):
        cleaned = super().clean()
        try: self.os = ServiceOrder.objects.get(id=cleaned["os_id"])
        except ServiceOrder.DoesNotExist: raise forms.ValidationError("Service Order not found.")
        try: self.tech = Technician.objects.get(id=cleaned["technician_id"])
        except Technician.DoesNotExist: raise forms.ValidationError("Technician not found.")
        return cleaned

class ReturnOSForm(forms.Form):
    os_id = forms.IntegerField()
    note = forms.CharField(required=False)
    def clean(self):
        cleaned = super().clean()
        try: self.os = ServiceOrder.objects.get(id=cleaned["os_id"])
        except ServiceOrder.DoesNotExist: raise forms.ValidationError("Service Order not found.")
        return cleaned

class CreateOSForm(forms.Form):
    folio = forms.CharField(max_length=40)
    device_id = forms.IntegerField()
    customer_failure = forms.CharField(max_length=200)
    initial_diagnostic = forms.CharField(max_length=200)
    date_in = forms.DateField(input_formats=["%Y-%m-%d","%Y/%m/%d"])
    reception_signed_at = forms.DateField(input_formats=["%Y-%m-%d","%Y/%m/%d"], required=False)
    def clean(self):
        cleaned = super().clean()
        if ServiceOrder.objects.filter(folio=cleaned.get("folio","")).exists():
            raise forms.ValidationError("folio already exists")
        try: self.device = Device.objects.get(id=cleaned["device_id"])
        except Device.DoesNotExist: raise forms.ValidationError("device not found")
        di = cleaned.get("date_in"); rsa = cleaned.get("reception_signed_at")
        if rsa:
            if rsa < di: raise forms.ValidationError("reception_signed_at must be >= date_in")
            if rsa > date.today(): raise forms.ValidationError("reception_signed_at cannot be in the future")
        return cleaned
