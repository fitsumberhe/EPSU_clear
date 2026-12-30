from django.conf import settings
from django.db import models
from django.utils import timezone


class ClearanceRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CLEARED = "CLEARED", "Cleared"

    student = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="clearance_request",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)
    finalized_at = models.DateTimeField(blank=True, null=True)
    finalized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="finalized_clearances",
    )

    def all_offices_approved(self):
        checks = self.checks.all()
        return checks.count() == 6 and all(c.decision == OfficeCheck.Decision.APPROVED for c in checks)

    def has_rejection(self):
        return self.checks.filter(decision=OfficeCheck.Decision.REJECTED).exists()

    def __str__(self):
        return f"{self.student.student_id or self.student.username} - {self.status}"


class OfficeCheck(models.Model):
    class Decision(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    request = models.ForeignKey(ClearanceRequest, on_delete=models.CASCADE, related_name="checks")
    office = models.CharField(max_length=30)
    decision = models.CharField(max_length=20, choices=Decision.choices, default=Decision.PENDING)
    note = models.TextField(blank=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("request", "office")

    def __str__(self):
        return f"{self.request.student.student_id} | {self.office}: {self.decision}"


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=60)
    detail = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action}: {self.detail[:50]}"
