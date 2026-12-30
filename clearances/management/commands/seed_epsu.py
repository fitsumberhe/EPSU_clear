from django.core.management.base import BaseCommand
from accounts.models import User
from clearances.models import ClearanceRequest, OfficeCheck

STUDENTS = [
    ("EPSU2500544", "Ephrata", "Daniel"),
    ("EPSU2500653", "Ewnet", "Yalewlaiker"),
    ("EPSU2500603", "Eyob", "Mekonnen"),
    ("EPSU2500237", "Fitsum", "Berhe"),
    ("EPSU2500242", "Hayat", "Tofik"),
    ]

OFFICES = [
    User.Office.LIBRARY,
    User.Office.FINANCE,
    User.Office.DEPARTMENT,
    User.Office.DORMITORY,
    User.Office.CAFETERIA,
    User.Office.COMPUTER_LAB,
]


class Command(BaseCommand):
    help = "Seed EPSU group students, 6 office workers, and registrar accounts."

    def handle(self, *args, **options):
        default_pw = "EpsuPass123!"

        for sid, first, last in STUDENTS:
            username = sid.lower()
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "role": User.Role.STUDENT,
                    "student_id": sid,
                },
            )
            user.set_password(default_pw)
            user.save()

            req, _ = ClearanceRequest.objects.get_or_create(student=user)
            for office in OFFICES:
                OfficeCheck.objects.get_or_create(request=req, office=office)

        for office in OFFICES:
            username = f"{office}_staff"
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": office.replace("_", " ").title(),
                    "role": User.Role.OFFICE,
                    "office": office,
                },
            )
            user.set_password(default_pw)
            user.save()

        registrar, _ = User.objects.get_or_create(
            username="registrar_user",
            defaults={
                "first_name": "EPSU",
                "last_name": "Registrar",
                "role": User.Role.REGISTRAR,
            },
        )
        registrar.set_password(default_pw)
        registrar.save()

        self.stdout.write(self.style.SUCCESS(f"Seeded students, offices, and registrar (password: {default_pw})"))
