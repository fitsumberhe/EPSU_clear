from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("EPSU Role Info", {"fields": ("role", "office", "student_id")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("EPSU Role Info", {"fields": ("role", "office", "student_id")}),
    )
    list_display = ("username", "first_name", "last_name", "role", "office", "student_id", "is_staff")
    list_filter = ("role", "office", "is_staff")
