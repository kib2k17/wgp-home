from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone

from accounts.decorators import role_required
from accounts.models import UserRole
from .models import Grievance, GrievanceStatus, GrievanceType, ReferralStatus
from .forms import GrievanceForm, GrievanceStatusForm


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CRO)
def grievances_dashboard(request):
    """Dashboard / list view with filters"""
    qs = Grievance.objects.select_related("beneficiary", "recorded_by")

    # Filters
    search = request.GET.get("search", "")
    status = request.GET.get("status", "")
    gtype = request.GET.get("type", "")
    referral = request.GET.get("referral_status", "")

    if search:
        qs = qs.filter(
            Q(subject__icontains=search)
            | Q(description__icontains=search)
            | Q(beneficiary__beneficiary_id__icontains=search)
            | Q(beneficiary__first_name__icontains=search)
            | Q(beneficiary__last_name__icontains=search)
            | Q(complainant_name__icontains=search)
            | Q(complainant_contact__icontains=search)
        )
    if status:
        qs = qs.filter(status=status)
    if gtype:
        qs = qs.filter(grievance_type=gtype)
    if referral:
        qs = qs.filter(referral_status=referral)

    paginator = Paginator(qs.order_by("-recorded_at"), 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Summary stats
    summary = qs.values("grievance_type").annotate(total=Count("id"))
    status_counts = qs.values("status").annotate(total=Count("id"))
    status_map = {item["status"]: item["total"] for item in status_counts}

    totals = {
        "total": qs.count(),
        "pending": status_map.get(GrievanceStatus.PENDING, 0),
        "in_progress": status_map.get(GrievanceStatus.IN_PROGRESS, 0),
        "resolved": status_map.get(GrievanceStatus.RESOLVED, 0),
        "closed": status_map.get(GrievanceStatus.CLOSED, 0),
        "referred": status_map.get(GrievanceStatus.REFERRED, 0),
    }

    context = {
        "grievances": page_obj,
        "search": search,
        "status_filter": status,
        "type_filter": gtype,
        "referral_filter": referral,
        "summary": summary,
        "status_counts": status_counts,
        "status_choices": GrievanceStatus.choices,
        "type_choices": GrievanceType.choices,
        "referral_choices": ReferralStatus.choices,
        "totals": totals,
    }
    return render(request, "grievances/dashboard.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CRO)
def add_grievance(request):
    """Add grievance"""
    if request.method == "POST":
        form = GrievanceForm(request.POST)
        if form.is_valid():
            grievance = form.save(commit=False)
            grievance.recorded_by = request.user
            grievance.save()
            messages.success(request, "Grievance recorded successfully.")
            return redirect("grievances:dashboard")
    else:
        form = GrievanceForm()

    return render(request, "grievances/add_grievance.html", {"form": form})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CRO)
def update_grievance(request, grievance_id):
    """Update status, action taken, referral status"""
    grievance = get_object_or_404(Grievance, pk=grievance_id)

    if request.method == "POST":
        form = GrievanceStatusForm(request.POST, instance=grievance)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.resolved_by = request.user if updated.status in [GrievanceStatus.RESOLVED, GrievanceStatus.CLOSED] else None
            updated.resolved_at = timezone.now() if updated.resolved_by else None
            updated.save()
            messages.success(request, "Grievance updated.")
            return redirect("grievances:view_grievance", grievance_id=grievance.id)
    else:
        form = GrievanceStatusForm(instance=grievance)

    return render(request, "grievances/update_grievance.html", {"form": form, "grievance": grievance})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CRO)
def view_grievance(request, grievance_id):
    grievance = get_object_or_404(Grievance, pk=grievance_id)
    return render(request, "grievances/view_grievance.html", {"grievance": grievance})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CRO)
def delete_grievance(request, grievance_id):
    grievance = get_object_or_404(Grievance, pk=grievance_id)
    grievance.delete()
    messages.success(request, "Grievance deleted.")
    return redirect("grievances:dashboard")
