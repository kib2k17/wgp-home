from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.db.models.functions import TruncDate
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from .models import ComplianceRecord, ComplianceReport, AttendanceStatus, AbsenceReason
from beneficiaries.models import Beneficiary
from .forms import ComplianceRecordForm, BeneficiaryStatusUpdateForm
from accounts.decorators import role_required
from accounts.models import UserRole


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def compliance_dashboard(request):
    """CVO Dashboard showing compliance overview"""
    user = request.user
    
    # Get records created by current user (unless super user)
    if user.is_super_user:
        records = ComplianceRecord.objects.all()
    else:
        records = ComplianceRecord.objects.filter(recorded_by=user)
    
    # Statistics
    today = timezone.now().date()
    this_month_start = today.replace(day=1)
    
    stats = {
        'total_records': records.count(),
        'today_records': records.filter(activity_date=today).count(),
        'this_month_records': records.filter(activity_date__gte=this_month_start).count(),
        'present_count': records.filter(status=AttendanceStatus.PRESENT).count(),
        'absent_count': records.filter(status=AttendanceStatus.ABSENT).count(),
        'exempted_count': records.filter(status=AttendanceStatus.EXEMPTED).count(),
        'pending_approvals': records.filter(is_approved=False).count(),
    }
    
    # Recent records
    recent_records = records.order_by('-activity_date', '-recorded_at')[:10]
    
    context = {
        'stats': stats,
        'recent_records': recent_records,
    }
    return render(request, 'compliance/dashboard.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def encode_attendance(request):
    """Encode attendance data"""
    if request.method == 'POST':
        form = ComplianceRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.recorded_by = request.user
            
            # Ensure status and is_absent are consistent
            if record.status == AttendanceStatus.ABSENT:
                record.is_absent = True
            elif record.status == AttendanceStatus.PRESENT:
                record.is_absent = False
            
            record.save()
            messages.success(request, f'Attendance recorded successfully for {record.beneficiary.full_name}')
            return redirect('compliance:list_records')
    else:
        form = ComplianceRecordForm()
    
    context = {
        'form': form,
        'page_title': 'Encode Attendance Data'
    }
    return render(request, 'compliance/encode_attendance.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def tag_absent(request, record_id=None):
    """Tag absents and reasons"""
    if record_id:
        record = get_object_or_404(ComplianceRecord, pk=record_id)
        if request.method == 'POST':
            form = ComplianceRecordForm(request.POST, instance=record)
            if form.is_valid():
                updated_record = form.save(commit=False)
                updated_record.recorded_by = request.user
                
                # Ensure consistency
                if updated_record.status == AttendanceStatus.ABSENT:
                    updated_record.is_absent = True
                elif updated_record.status == AttendanceStatus.PRESENT:
                    updated_record.is_absent = False
                
                updated_record.save()
                messages.success(request, f'Absence tagged successfully for {updated_record.beneficiary.full_name}')
                return redirect('compliance:list_records')
        else:
            form = ComplianceRecordForm(instance=record)
    else:
        if request.method == 'POST':
            form = ComplianceRecordForm(request.POST)
            if form.is_valid():
                record = form.save(commit=False)
                record.recorded_by = request.user
                record.status = AttendanceStatus.ABSENT
                record.is_absent = True
                record.save()
                messages.success(request, f'Absence tagged successfully for {record.beneficiary.full_name}')
                return redirect('compliance:list_records')
        else:
            form = ComplianceRecordForm(initial={'status': AttendanceStatus.ABSENT, 'is_absent': True})
    
    context = {
        'form': form,
        'page_title': 'Tag Absent Beneficiaries',
        'record_id': record_id
    }
    return render(request, 'compliance/tag_absent.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def list_records(request):
    """List all compliance records"""
    user = request.user
    
    if user.is_super_user:
        records = ComplianceRecord.objects.all()
    else:
        records = ComplianceRecord.objects.filter(recorded_by=user)
    
    # Search and filters
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')
    
    if search_query:
        records = records.filter(
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query) |
            Q(activity_type__icontains=search_query)
        )
    
    if status_filter:
        records = records.filter(status=status_filter)
    
    if date_filter:
        records = records.filter(activity_date=date_filter)
    
    # Pagination
    paginator = Paginator(records.order_by('-activity_date', '-recorded_at'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'records': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'date_filter': date_filter,
    }
    return render(request, 'compliance/list_records.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def compliance_list(request):
    """Generate compliance list (presents, non-attendees, exempted, absent)"""
    activity_date = request.GET.get('activity_date', timezone.now().date())
    activity_type = request.GET.get('activity_type', '')
    
    if isinstance(activity_date, str):
        try:
            activity_date = datetime.strptime(activity_date, '%Y-%m-%d').date()
        except:
            activity_date = timezone.now().date()
    
    # Get records for the specified activity date and type
    if activity_type:
        records = ComplianceRecord.objects.filter(
            activity_date=activity_date,
            activity_type__icontains=activity_type
        )
    else:
        records = ComplianceRecord.objects.filter(activity_date=activity_date)
    
    # Categorize records
    presents = records.filter(status=AttendanceStatus.PRESENT)
    absents = records.filter(status=AttendanceStatus.ABSENT)
    exempted = records.filter(status=AttendanceStatus.EXEMPTED)
    
    # Get all active beneficiaries
    all_beneficiaries = Beneficiary.objects.filter(status='ACTIVE')
    recorded_beneficiary_ids = records.values_list('beneficiary_id', flat=True)
    non_attendees = all_beneficiaries.exclude(id__in=recorded_beneficiary_ids)
    
    context = {
        'activity_date': activity_date,
        'activity_type': activity_type,
        'presents': presents,
        'absents': absents,
        'exempted': exempted,
        'non_attendees': non_attendees,
        'total_present': presents.count(),
        'total_absent': absents.count(),
        'total_exempted': exempted.count(),
        'total_non_attendees': non_attendees.count(),
    }
    return render(request, 'compliance/compliance_list.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def update_beneficiary_status(request):
    """Update beneficiary status (freeze to active, etc.)"""
    if request.method == 'POST':
        form = BeneficiaryStatusUpdateForm(request.POST)
        if form.is_valid():
            beneficiary = form.cleaned_data['beneficiary']
            new_status = form.cleaned_data['new_status']
            notes = form.cleaned_data.get('notes', '')
            
            old_status = beneficiary.status
            beneficiary.status = new_status
            
            # Handle freeze/unfreeze
            if new_status == 'ACTIVE' and old_status == 'FROZEN':
                beneficiary.frozen_by = None
                beneficiary.frozen_at = None
                beneficiary.freeze_reason = None
            elif new_status == 'FROZEN':
                beneficiary.frozen_by = request.user
                beneficiary.frozen_at = timezone.now()
                beneficiary.freeze_reason = notes
            
            beneficiary.updated_by = request.user
            beneficiary.save()
            
            messages.success(request, f'Beneficiary status updated from {old_status} to {new_status} for {beneficiary.full_name}')
            return redirect('compliance:update_status')
    else:
        form = BeneficiaryStatusUpdateForm()
    
    context = {
        'form': form,
        'page_title': 'Update Beneficiary Status'
    }
    return render(request, 'compliance/update_status.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def generate_report(request):
    """Generate compliance reports"""
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        report_type = request.POST.get('report_type', 'summary')
        
        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        except:
            messages.error(request, 'Invalid date format')
            return redirect('compliance:generate_report')
        
        user = request.user
        if user.is_super_user:
            records = ComplianceRecord.objects.filter(activity_date__range=[start_date, end_date])
        else:
            records = ComplianceRecord.objects.filter(
                activity_date__range=[start_date, end_date],
                recorded_by=user
            )
        
        # Generate statistics
        stats = {
            'total_records': records.count(),
            'present_count': records.filter(status=AttendanceStatus.PRESENT).count(),
            'absent_count': records.filter(status=AttendanceStatus.ABSENT).count(),
            'exempted_count': records.filter(status=AttendanceStatus.EXEMPTED).count(),
            'approved_count': records.filter(is_approved=True).count(),
            'pending_approval_count': records.filter(is_approved=False).count(),
        }
        
        # Absence reasons breakdown
        absence_reasons = records.filter(is_absent=True).values('absence_reason').annotate(
            count=Count('id')
        )
        
        context = {
            'start_date': start_date,
            'end_date': end_date,
            'report_type': report_type,
            'stats': stats,
            'records': records.order_by('-activity_date'),
            'absence_reasons': absence_reasons,
        }
        
        return render(request, 'compliance/report.html', context)
    
    # Default: show form
    today = timezone.now().date()
    context = {
        'default_start_date': today.replace(day=1),  # First day of current month
        'default_end_date': today,
    }
    return render(request, 'compliance/generate_report.html', context)
