from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import RoleLoginForm
from .models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect("role_dashboard")

    form = RoleLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("role_dashboard")

    return render(request, "accounts/login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def role_dashboard(request):
    user = request.user
    if user.role == User.Role.STUDENT:
        return redirect("student_dashboard")
    if user.role == User.Role.OFFICE:
        return redirect("office_dashboard")
    if user.role == User.Role.REGISTRAR:
        return redirect("registrar_dashboard")
    return redirect("/admin/")

