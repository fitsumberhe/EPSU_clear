from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from accounts.views import role_dashboard

urlpatterns = [
    path("", RedirectView.as_view(url="/accounts/login/", permanent=False)),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", role_dashboard, name="role_dashboard"),
    path("", include("clearances.urls")),
]

