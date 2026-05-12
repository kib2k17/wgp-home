from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count
from django.utils import timezone
from datetime import datetime
from decimal import Decimal

from accounts.decorators import role_required
from accounts.models import UserRole
from beneficiaries.models import Beneficiary
from .models import Retailer, RedemptionRecord, SettlementReport, RedemptionStatus
from .forms import RetailerForm


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def retail_dashboard(request):
    """Retail Management Officer dashboard"""
    user = request.user

    if user.is_super_user:
        redemptions = RedemptionRecord.objects.all()
        retailers = Retailer.objects.all()
    else:
        redemptions = RedemptionRecord.objects.filter(recorded_by=user)
        retailers = Retailer.objects.filter(created_by=user) | Retailer.objects.filter(is_active=True)

    # Aggregate stats for quick, meaningful insights
    total_counts = redemptions.aggregate(
        total_amount=Sum("amount"),
        total_count=Count("id"),
        completed_amount=Sum("amount", filter=Q(status=RedemptionStatus.COMPLETED)),
        pending_amount=Sum("amount", filter=Q(status=RedemptionStatus.PENDING)),
        cancelled_amount=Sum("amount", filter=Q(status=RedemptionStatus.CANCELLED)),
    )

    today = timezone.now().date()
    today_amount = redemptions.filter(redemption_date=today, status=RedemptionStatus.COMPLETED).aggregate(
        sum=Sum("amount")
    )["sum"] or Decimal("0.00")

    completed_count = redemptions.filter(status=RedemptionStatus.COMPLETED).count()
    avg_amount = (
        (total_counts["total_amount"] or Decimal("0.00")) / completed_count if completed_count else Decimal("0.00")
    )

    stats = {
        "total_redemptions": total_counts["total_count"] or 0,
        "total_amount": total_counts["total_amount"] or Decimal("0.00"),
        "pending": redemptions.filter(status=RedemptionStatus.PENDING).count(),
        "pending_amount": total_counts["pending_amount"] or Decimal("0.00"),
        "completed": completed_count,
        "completed_amount": total_counts["completed_amount"] or Decimal("0.00"),
        "cancelled": redemptions.filter(status=RedemptionStatus.CANCELLED).count(),
        "cancelled_amount": total_counts["cancelled_amount"] or Decimal("0.00"),
        "total_retailers": retailers.count(),
        "today_redemptions": redemptions.filter(redemption_date=today).count(),
        "today_amount": today_amount,
        "unique_beneficiaries": redemptions.values("beneficiary_id").distinct().count(),
        "avg_completed_amount": avg_amount,
    }

    recent_redemptions = redemptions.select_related("beneficiary", "retailer").order_by("-redemption_date", "-recorded_at")[:10]
    top_retailers = (
        redemptions.filter(status=RedemptionStatus.COMPLETED)
        .values("retailer__retailer_name")
        .annotate(total_amount=Sum("amount"), total_count=Count("id"))
        .order_by("-total_amount")[:5]
    )
    
    # Retailer status information
    active_retailers_count = retailers.filter(is_active=True).count()
    inactive_retailers_count = retailers.filter(is_active=False).count()
    recently_modified_retailers = retailers.order_by("-updated_at")[:10]
    
    retailer_stats = {
        "active_count": active_retailers_count,
        "inactive_count": inactive_retailers_count,
        "total_count": retailers.count(),
    }

    context = {
        "stats": stats,
        "recent_redemptions": recent_redemptions,
        "top_retailers": top_retailers,
        "retailer_stats": retailer_stats,
        "recently_modified_retailers": recently_modified_retailers,
    }
    return render(request, "retail/dashboard.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def add_retailer(request):
    """Add retailer information"""
    if request.method == "POST":
        form = RetailerForm(request.POST)
        if form.is_valid():
            retailer = form.save(commit=False)
            retailer.created_by = request.user
            retailer.save()
            messages.success(request, f'Retailer "{retailer.retailer_name}" added successfully.')
            return redirect("retail:list_retailers")
    else:
        form = RetailerForm()

    return render(request, "retail/add_retailer.html", {"form": form})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def list_retailers(request):
    """List retailers with filters"""
    qs = Retailer.objects.all()
    
    # Search query
    search_query = request.GET.get("search", "")
    if search_query:
        qs = qs.filter(
            Q(retailer_name__icontains=search_query)
            | Q(owner_name__icontains=search_query)
            | Q(barangay__icontains=search_query)
            | Q(city_municipality__icontains=search_query)
        )
    
    # Status filter
    status_filter = request.GET.get("status", "")
    if status_filter == "active":
        qs = qs.filter(is_active=True)
    elif status_filter == "inactive":
        qs = qs.filter(is_active=False)
    
    # City/Municipality filter
    city_filter = request.GET.get("city", "")
    if city_filter:
        qs = qs.filter(city_municipality__icontains=city_filter)
    
    # Province filter
    province_filter = request.GET.get("province", "")
    if province_filter:
        qs = qs.filter(province__icontains=province_filter)
    
    # Get unique values for filter dropdowns
    cities = Retailer.objects.values_list('city_municipality', flat=True).distinct().order_by('city_municipality')
    provinces = Retailer.objects.values_list('province', flat=True).distinct().order_by('province')

    paginator = Paginator(qs.order_by("retailer_name"), 25)
    page_obj = paginator.get_page(request.GET.get("page"))
    
    context = {
        "retailers": page_obj,
        "search_query": search_query,
        "status_filter": status_filter,
        "city_filter": city_filter,
        "province_filter": province_filter,
        "cities": cities,
        "provinces": provinces,
    }
    return render(request, "retail/list_retailers.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def view_retailer(request, retailer_id):
    """View retailer details"""
    retailer = get_object_or_404(Retailer, pk=retailer_id)
    
    # Get redemption statistics for this retailer
    redemptions = RedemptionRecord.objects.filter(retailer=retailer)
    redemption_stats = {
        'total_count': redemptions.count(),
        'total_amount': redemptions.aggregate(Sum('amount'))['amount__sum'] or Decimal('0.00'),
        'completed_count': redemptions.filter(status=RedemptionStatus.COMPLETED).count(),
        'pending_count': redemptions.filter(status=RedemptionStatus.PENDING).count(),
    }
    
    recent_redemptions = redemptions.select_related('beneficiary').order_by('-redemption_date', '-recorded_at')[:10]
    
    context = {
        "retailer": retailer,
        "redemption_stats": redemption_stats,
        "recent_redemptions": recent_redemptions,
    }
    return render(request, "retail/view_retailer.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def edit_retailer(request, retailer_id):
    """Edit retailer information"""
    retailer = get_object_or_404(Retailer, pk=retailer_id)
    
    if request.method == "POST":
        form = RetailerForm(request.POST, instance=retailer)
        if form.is_valid():
            retailer = form.save()
            messages.success(request, f'Retailer "{retailer.retailer_name}" updated successfully.')
            return redirect("retail:view_retailer", retailer_id=retailer.id)
    else:
        form = RetailerForm(instance=retailer)

    return render(request, "retail/edit_retailer.html", {"form": form, "retailer": retailer})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def toggle_retailer_status(request, retailer_id):
    """Toggle retailer active/inactive status"""
    retailer = get_object_or_404(Retailer, pk=retailer_id)
    
    retailer.is_active = not retailer.is_active
    retailer.save()
    
    status_text = "activated" if retailer.is_active else "deactivated"
    messages.success(request, f'Retailer "{retailer.retailer_name}" has been {status_text}.')
    
    return redirect("retail:list_retailers")


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def bulk_action_retailers(request):
    """Handle bulk actions on retailers"""
    if request.method == "POST":
        action = request.POST.get("action")
        retailer_ids = request.POST.getlist("retailer_ids")
        
        if not retailer_ids:
            messages.warning(request, "Please select at least one retailer.")
            return redirect("retail:list_retailers")
        
        retailers = Retailer.objects.filter(id__in=retailer_ids)
        count = 0
        
        if action == "activate":
            retailers.update(is_active=True)
            count = retailers.count()
            messages.success(request, f"{count} retailer(s) activated successfully.")
        
        elif action == "deactivate":
            retailers.update(is_active=False)
            count = retailers.count()
            messages.success(request, f"{count} retailer(s) deactivated successfully.")
        
        elif action == "delete":
            # Check if retailers have redemption records
            retailers_with_redemptions = retailers.filter(redemption_records__isnull=False).distinct()
            if retailers_with_redemptions.exists():
                messages.error(
                    request,
                    f"Cannot delete {retailers_with_redemptions.count()} retailer(s) because they have redemption records. "
                    "Please deactivate them instead."
                )
                return redirect("retail:list_retailers")
            
            retailer_names = [r.retailer_name for r in retailers]
            count = retailers.count()
            retailers.delete()
            messages.success(request, f"{count} retailer(s) deleted: {', '.join(retailer_names[:5])}{'...' if count > 5 else ''}")
        
        else:
            messages.error(request, "Invalid action selected.")
    
    return redirect("retail:list_retailers")


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def redemption_history(request):
    """View redemption history with filters"""
    records = RedemptionRecord.objects.select_related("beneficiary", "retailer").all()
    search_query = request.GET.get("search", "")
    status_filter = request.GET.get("status", "")
    date_filter = request.GET.get("date", "")
    retailer_filter = request.GET.get("retailer", "")

    if search_query:
        records = records.filter(
            Q(beneficiary__first_name__icontains=search_query)
            | Q(beneficiary__last_name__icontains=search_query)
            | Q(beneficiary__beneficiary_id__icontains=search_query)
            | Q(retailer__retailer_name__icontains=search_query)
        )
    if status_filter:
        records = records.filter(status=status_filter)
    if retailer_filter:
        records = records.filter(retailer_id=retailer_filter)
    if date_filter:
        records = records.filter(redemption_date=date_filter)

    paginator = Paginator(records.order_by("-redemption_date", "-recorded_at"), 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "records": page_obj,
        "search_query": search_query,
        "status_filter": status_filter,
        "date_filter": date_filter,
        "retailer_filter": retailer_filter,
        "retailers": Retailer.objects.filter(is_active=True),
    }
    return render(request, "retail/redemption_history.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def update_redemption_status(request, record_id):
    """Update beneficiary redemption status"""
    record = get_object_or_404(RedemptionRecord, pk=record_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        notes = request.POST.get("notes", "")
        if new_status in RedemptionStatus.values:
            record.status = new_status
            if notes:
                record.notes = (record.notes or "") + f"\n{notes}"
            record.save()
            messages.success(request, f"Redemption status updated to {record.get_status_display()} for {record.beneficiary.full_name}")
        else:
            messages.error(request, "Invalid status selected.")
        return redirect("retail:redemption_history")

    return render(request, "retail/update_redemption_status.html", {"record": record, "statuses": RedemptionStatus.choices})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def generate_attendance_list(request):
    """Generate attendance list (active beneficiaries)"""
    activity_date = request.GET.get("activity_date", timezone.now().date())
    if isinstance(activity_date, str):
        try:
            activity_date = datetime.strptime(activity_date, "%Y-%m-%d").date()
        except Exception:
            activity_date = timezone.now().date()

    beneficiaries = Beneficiary.objects.filter(status="ACTIVE", is_archived=False).order_by("last_name", "first_name")

    context = {
        "activity_date": activity_date,
        "beneficiaries": beneficiaries,
        "total_count": beneficiaries.count(),
    }
    return render(request, "retail/attendance_list.html", context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.RMO)
def generate_settlement_report(request):
    """Generate settlement report for retailers"""
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    retailer_id = request.GET.get("retailer_id")

    settlements = []
    selected_retailer = None

    if start_date and end_date:
        try:
            start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
        except Exception:
            messages.error(request, "Invalid date range")
            return redirect("retail:generate_settlement_report")

        records = RedemptionRecord.objects.filter(redemption_date__range=[start_date, end_date], status=RedemptionStatus.COMPLETED)
        if retailer_id:
            records = records.filter(retailer_id=retailer_id)
            selected_retailer = Retailer.objects.filter(id=retailer_id).first()

        grouped = records.values("retailer__retailer_name", "retailer_id").annotate(
            total_amount=Sum("amount"), total_count=Count("id")
        ).order_by("retailer__retailer_name")

        settlements = grouped

    context = {
        "start_date": start_date,
        "end_date": end_date,
        "retailer_id": retailer_id,
        "selected_retailer": selected_retailer,
        "settlements": settlements,
        "retailers": Retailer.objects.filter(is_active=True),
    }
    return render(request, "retail/generate_settlement_report.html", context)
