from django.db import models
from django.conf import settings

class Profile(models.Model):
    ADMIN="Admin"; SUPERVISOR="Supervisor"; TECHNICIAN="Technician"; AUDITOR="Auditor"
    ROLES = [(ADMIN,ADMIN),(SUPERVISOR,SUPERVISOR),(TECHNICIAN,TECHNICIAN),(AUDITOR,AUDITOR)]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=ROLES, default=TECHNICIAN)
    technician_id = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
