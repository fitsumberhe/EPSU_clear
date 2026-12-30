from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from accounts.models import User
from .forms import OfficeDecisionForm, StudentIdLookupForm
from .models import AuditLog, ClearanceRequest, OfficeCheck


def _log(actor, action, detail):
    AuditLog.objects.create(actor=actor, action=action, detail=detail)


@login_required
def student_dashboard(request):
    if request.user.role != User.Role.STUDENT:
        return redirect("role_dashboard")

    clearance, _ = ClearanceRequest.objects.get_or_create(student=request.user)
    checks = clearance.checks.order_by("office")
    return render(
        request,
        "clearances/student_dashboard.html",
        {"clearance": clearance, "checks": checks},
    )


@login_required
def re_request_office(request, check_id):
    if request.user.role != User.Role.STUDENT or request.method != "POST":
        return redirect("role_dashboard")

    check = get_object_or_404(OfficeCheck, id=check_id, request__student=request.user)
    if check.decision == OfficeCheck.Decision.REJECTED:
        check.decision = OfficeCheck.Decision.PENDING
        check.note = ""
        check.updated_by = request.user
        check.save()
        _log(request.user, "RE_REQUEST", f"{request.user.student_id} re-requested {check.office}")
        messages.success(request, f"Re-requested check for {check.office}.")
    return redirect("student_dashboard")


@login_required
def office_dashboard(request):
    if request.user.role != User.Role.OFFICE or not request.user.office:
        return redirect("role_dashboard")

    lookup_form = StudentIdLookupForm(request.GET or None)
    selected_check = None

    if lookup_form.is_valid():
        sid = lookup_form.cleaned_data["student_id"].strip().upper()
        student = User.objects.filter(role=User.Role.STUDENT, student_id=sid).first()
        if not student:
            messages.error(request, f"No student found with ID {sid}.")
        else:
            clearance, _ = ClearanceRequest.objects.get_or_create(student=student)
            selected_check, _ = OfficeCheck.objects.get_or_create(
                request=clearance,
                office=request.user.office,
            )

    if request.method == "POST":
        check_id = request.POST.get("check_id")
        selected_check = get_object_or_404(OfficeCheck, id=check_id, office=request.user.office)
        decision_form = OfficeDecisionForm(request.POST)
        if decision_form.is_valid():
            selected_check.decision = decision_form.cleaned_data["decision"]
            selected_check.note = (decision_form.cleaned_data["note"] or "").strip()
            selected_check.updated_by = request.user
            selected_check.save()
            _log(
                request.user,
                f"OFFICE_{selected_check.decision}",
                f"{selected_check.request.student.student_id} @ {request.user.office}: {selected_check.note}",
            )
            messages.success(
                request,
                f"Saved {selected_check.decision} for {selected_check.request.student.student_id}.",
            )
            return redirect(f"/office/?student_id={selected_check.request.student.student_id}")
    else:
        decision_form = OfficeDecisionForm(
            initial={
                "decision": selected_check.decision if selected_check else OfficeCheck.Decision.APPROVED,
                "note": selected_check.note if selected_check else "",
            }
        )

    recent_checks = (
        OfficeCheck.objects.filter(office=request.user.office)
        .select_related("request__student")
        .order_by("-updated_at")[:20]
    )
    return render(
        request,
        "clearances/office_dashboard.html",
        {
            "lookup_form": lookup_form,
            "decision_form": decision_form,
            "selected_check": selected_check,
            "recent_checks": recent_checks,
        },
    )


@login_required
def registrar_dashboard(request):
    if request.user.role != User.Role.REGISTRAR:
        return redirect("role_dashboard")

    clearances = (
        ClearanceRequest.objects.select_related("student")
        .prefetch_related("checks")
        .order_by("student__student_id")
    )
    rows = [
        {
            "clearance": c,
            "can_finalize": c.all_offices_approved() and c.status != ClearanceRequest.Status.CLEARED,
            "approved_count": c.checks.filter(decision=OfficeCheck.Decision.APPROVED).count(),
        }
        for c in clearances
    ]

    logs = AuditLog.objects.select_related("actor")[:25]
    return render(request, "clearances/registrar_dashboard.html", {"rows": rows, "logs": logs})


@login_required
def finalize_clearance(request, clearance_id):
    if request.user.role != User.Role.REGISTRAR or request.method != "POST":
        return redirect("role_dashboard")

    clearance = get_object_or_404(ClearanceRequest, id=clearance_id)
    if not clearance.all_offices_approved():
        messages.error(request, "Cannot finalize: all 6 offices must approve first.")
        return redirect("registrar_dashboard")

    clearance.status = ClearanceRequest.Status.CLEARED
    clearance.finalized_at = timezone.now()
    clearance.finalized_by = request.user
    clearance.save()
    _log(request.user, "FINAL_CLEARANCE", f"Cleared {clearance.student.student_id}")
    messages.success(request, f"Final clearance granted for {clearance.student.student_id}.")
    return redirect("registrar_dashboard")
