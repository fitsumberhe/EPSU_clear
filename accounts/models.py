from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        OFFICE = "office", "Office Worker"
        REGISTRAR = "registrar", "Registrar"
        ADMIN = "admin", "Administrator"

    class Office(models.TextChoices):
        LIBRARY = "library", "Library"
        FINANCE = "finance", "Finance"
        DEPARTMENT = "department", "Department Head"
        DORMITORY = "dormitory", "Dormitory"
        CAFETERIA = "cafeteria", "Cafeteria"
        COMPUTER_LAB = "computer_lab", "Computer Lab"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    office = models.CharField(max_length=30, choices=Office.choices, blank=True, null=True)
    student_id = models.CharField(max_length=30, blank=True, null=True, unique=True)

    def save(self, *args, **kwargs):
        if self.student_id:
            self.student_id = self.student_id.strip().upper()
        if self.role != self.Role.OFFICE:
            self.office = None
        super().save(*args, **kwargs)
