from django.urls import path
from . import views

urlpatterns = [
    path("student/", views.student_dashboard, name="student_dashboard"),
    path("student/re-request/<int:check_id>/", views.re_request_office, name="re_request_office"),
    path("office/", views.office_dashboard, name="office_dashboard"),
    path("registrar/", views.registrar_dashboard, name="registrar_dashboard"),
    path("registrar/finalize/<int:clearance_id>/", views.finalize_clearance, name="finalize_clearance"),
]
