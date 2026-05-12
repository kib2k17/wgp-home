from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from django.db.models import Q

from accounts.decorators import role_required
from accounts.models import UserRole
from beneficiaries.models import Beneficiary, BeneficiaryStatus
from .models import HouseholdVisit, ExemptionRequest, CaseManagementPlan, ExemptionStatus
from .forms import (
    HouseholdVisitForm, FreezeUnfreezeForm, ExemptionRequestForm,
    ExemptionValidationForm, CaseManagementPlanForm, CasePlanUpdateForm
)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def swo_dashboard(request):
    """Social Welfare Officer Dashboard"""
    user = request.user
    
    if user.is_super_user:
        visits = HouseholdVisit.objects.all()
        exemption_requests = ExemptionRequest.objects.all()
        case_plans = CaseManagementPlan.objects.all()
        frozen_beneficiaries = Beneficiary.objects.filter(status=BeneficiaryStatus.FROZEN)
    else:
        visits = HouseholdVisit.objects.filter(visited_by=user)
        exemption_requests = ExemptionRequest.objects.all()  # SWO can see all for validation
        case_plans = CaseManagementPlan.objects.filter(created_by=user)
        frozen_beneficiaries = Beneficiary.objects.filter(status=BeneficiaryStatus.FROZEN, frozen_by=user)
    
    today = timezone.now().date()
    
    stats = {
        'total_visits': visits.count(),
        'today_visits': visits.filter(visit_date=today).count(),
        'pending_exemptions': exemption_requests.filter(status=ExemptionStatus.PENDING).count(),
        'approved_exemptions': exemption_requests.filter(status=ExemptionStatus.APPROVED).count(),
        'rejected_exemptions': exemption_requests.filter(status=ExemptionStatus.REJECTED).count(),
        'active_case_plans': case_plans.filter(is_active=True, is_completed=False).count(),
        'completed_case_plans': case_plans.filter(is_completed=True).count(),
        'frozen_beneficiaries': frozen_beneficiaries.count(),
        'follow_ups_required': visits.filter(follow_up_required=True, follow_up_date__gte=today).count(),
    }
    
    recent_visits = visits.order_by('-visit_date', '-recorded_at')[:10]
    pending_exemptions = exemption_requests.filter(status=ExemptionStatus.PENDING).order_by('-requested_at')[:10]
    
    context = {
        'stats': stats,
        'recent_visits': recent_visits,
        'pending_exemptions': pending_exemptions,
    }
    return render(request, 'social_welfare/dashboard.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def document_visit(request, visit_id=None):
    """Document household visits, case notes, and referrals"""
    if visit_id:
        visit = get_object_or_404(HouseholdVisit, pk=visit_id)
        if request.method == 'POST':
            form = HouseholdVisitForm(request.POST, instance=visit)
            if form.is_valid():
                visit = form.save(commit=False)
                visit.visited_by = request.user
                visit.save()
                messages.success(request, f'Household visit updated successfully for {visit.beneficiary.full_name}')
                return redirect('social_welfare:list_visits')
        else:
            form = HouseholdVisitForm(instance=visit)
    else:
        if request.method == 'POST':
            form = HouseholdVisitForm(request.POST)
            if form.is_valid():
                visit = form.save(commit=False)
                visit.visited_by = request.user
                visit.save()
                messages.success(request, f'Household visit documented successfully for {visit.beneficiary.full_name}')
                return redirect('social_welfare:list_visits')
        else:
            form = HouseholdVisitForm()
    
    context = {
        'form': form,
        'visit_id': visit_id,
        'page_title': 'Document Household Visit' if not visit_id else 'Update Household Visit'
    }
    return render(request, 'social_welfare/document_visit.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def list_visits(request):
    """List household visits"""
    user = request.user
    
    if user.is_super_user:
        visits = HouseholdVisit.objects.all()
    else:
        visits = HouseholdVisit.objects.filter(visited_by=user)
    
    search_query = request.GET.get('search', '')
    visit_type_filter = request.GET.get('visit_type', '')
    date_filter = request.GET.get('date', '')
    follow_up_filter = request.GET.get('follow_up', '')
    
    if search_query:
        visits = visits.filter(
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query) |
            Q(case_notes__icontains=search_query)
        )
    
    if visit_type_filter:
        visits = visits.filter(visit_type=visit_type_filter)
    
    if date_filter:
        visits = visits.filter(visit_date=date_filter)
    
    if follow_up_filter == 'required':
        visits = visits.filter(follow_up_required=True)
    elif follow_up_filter == 'not_required':
        visits = visits.filter(follow_up_required=False)
    
    paginator = Paginator(visits.order_by('-visit_date', '-recorded_at'), 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'visits': page_obj,
        'search_query': search_query,
        'visit_type_filter': visit_type_filter,
        'date_filter': date_filter,
        'follow_up_filter': follow_up_filter,
    }
    return render(request, 'social_welfare/list_visits.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def view_visit(request, visit_id):
    """View household visit details"""
    visit = get_object_or_404(HouseholdVisit, pk=visit_id)
    return render(request, 'social_welfare/view_visit.html', {'visit': visit})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def freeze_unfreeze_account(request):
    """Freeze/unfreeze accounts based on validation"""
    if request.method == 'POST':
        form = FreezeUnfreezeForm(request.POST)
        if form.is_valid():
            beneficiary = form.cleaned_data['beneficiary']
            action = form.cleaned_data['action']
            reason = form.cleaned_data['reason']
            
            old_status = beneficiary.status
            
            if action == 'FREEZE':
                beneficiary.status = BeneficiaryStatus.FROZEN
                beneficiary.frozen_by = request.user
                beneficiary.frozen_at = timezone.now()
                beneficiary.freeze_reason = reason
                messages.success(request, f'Account frozen for {beneficiary.full_name}')
            elif action == 'UNFREEZE':
                beneficiary.status = BeneficiaryStatus.ACTIVE
                beneficiary.frozen_by = None
                beneficiary.frozen_at = None
                beneficiary.freeze_reason = None
                messages.success(request, f'Account unfrozen for {beneficiary.full_name}')
            
            beneficiary.updated_by = request.user
            beneficiary.save()
            
            return redirect('social_welfare:freeze_unfreeze')
    else:
        form = FreezeUnfreezeForm()
    
    # Get frozen beneficiaries
    frozen_beneficiaries = Beneficiary.objects.filter(status=BeneficiaryStatus.FROZEN).order_by('-frozen_at')[:20]
    
    context = {
        'form': form,
        'frozen_beneficiaries': frozen_beneficiaries,
    }
    return render(request, 'social_welfare/freeze_unfreeze.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def list_exemption_requests(request):
    """List exemption requests"""
    requests = ExemptionRequest.objects.all()
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        requests = requests.filter(
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query) |
            Q(request_reason__icontains=search_query)
        )
    
    if status_filter:
        requests = requests.filter(status=status_filter)
    
    paginator = Paginator(requests.order_by('-requested_at'), 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'requests': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'social_welfare/list_exemptions.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def add_exemption_request(request):
    """Add exemption request"""
    if request.method == 'POST':
        form = ExemptionRequestForm(request.POST, request.FILES)
        if form.is_valid():
            exemption = form.save()
            messages.success(request, f'Exemption request added for {exemption.beneficiary.full_name}')
            return redirect('social_welfare:list_exemptions')
    else:
        form = ExemptionRequestForm()
    
    return render(request, 'social_welfare/add_exemption.html', {'form': form})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def view_exemption(request, request_id):
    """View exemption request details (read-only)"""
    exemption = get_object_or_404(ExemptionRequest, pk=request_id)
    
    context = {
        'exemption': exemption,
        'read_only': True,
    }
    return render(request, 'social_welfare/view_exemption.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def validate_exemption(request, request_id):
    """Validate exemption requests and record outcomes"""
    exemption = get_object_or_404(ExemptionRequest, pk=request_id)
    
    if request.method == 'POST':
        form = ExemptionValidationForm(request.POST, instance=exemption)
        if form.is_valid():
            exemption = form.save(commit=False)
            exemption.validated_by = request.user
            exemption.validated_at = timezone.now()
            exemption.save()
            
            status_text = exemption.get_status_display()
            messages.success(request, f'Exemption request {status_text.lower()} for {exemption.beneficiary.full_name}')
            return redirect('social_welfare:list_exemptions')
    else:
        form = ExemptionValidationForm(instance=exemption)
    
    context = {
        'form': form,
        'exemption': exemption,
    }
    return render(request, 'social_welfare/validate_exemption.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def list_case_plans(request):
    """List case management plans"""
    user = request.user
    
    if user.is_super_user:
        plans = CaseManagementPlan.objects.all()
    else:
        plans = CaseManagementPlan.objects.filter(created_by=user)
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        plans = plans.filter(
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query) |
            Q(plan_title__icontains=search_query)
        )
    
    if status_filter == 'active':
        plans = plans.filter(is_active=True, is_completed=False)
    elif status_filter == 'completed':
        plans = plans.filter(is_completed=True)
    elif status_filter == 'inactive':
        plans = plans.filter(is_active=False, is_completed=False)
    
    paginator = Paginator(plans.order_by('-created_at'), 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    
    context = {
        'plans': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'social_welfare/list_case_plans.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def create_case_plan(request, plan_id=None):
    """Create or update case management plan"""
    if plan_id:
        plan = get_object_or_404(CaseManagementPlan, pk=plan_id)
        if request.method == 'POST':
            form = CaseManagementPlanForm(request.POST, instance=plan)
            if form.is_valid():
                plan = form.save(commit=False)
                if not plan.created_by:
                    plan.created_by = request.user
                plan.save()
                messages.success(request, f'Case management plan updated for {plan.beneficiary.full_name}')
                return redirect('social_welfare:list_case_plans')
        else:
            form = CaseManagementPlanForm(instance=plan)
    else:
        if request.method == 'POST':
            form = CaseManagementPlanForm(request.POST)
            if form.is_valid():
                plan = form.save(commit=False)
                plan.created_by = request.user
                plan.save()
                messages.success(request, f'Case management plan created for {plan.beneficiary.full_name}')
                return redirect('social_welfare:list_case_plans')
        else:
            form = CaseManagementPlanForm()
    
    context = {
        'form': form,
        'plan_id': plan_id,
        'page_title': 'Create Case Management Plan' if not plan_id else 'Update Case Management Plan'
    }
    return render(request, 'social_welfare/create_case_plan.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def view_case_plan(request, plan_id):
    """View case management plan details"""
    plan = get_object_or_404(CaseManagementPlan, pk=plan_id)
    return render(request, 'social_welfare/view_case_plan.html', {'plan': plan})


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO)
def update_case_plan(request, plan_id):
    """Update case management plan (follow-through)"""
    plan = get_object_or_404(CaseManagementPlan, pk=plan_id)
    
    if request.method == 'POST':
        form = CasePlanUpdateForm(request.POST, instance=plan)
        if form.is_valid():
            plan = form.save()
            messages.success(request, f'Case management plan updated for {plan.beneficiary.full_name}')
            return redirect('social_welfare:view_case_plan', plan_id=plan.id)
    else:
        form = CasePlanUpdateForm(instance=plan)
    
    context = {
        'form': form,
        'plan': plan,
    }
    return render(request, 'social_welfare/update_case_plan.html', context)
