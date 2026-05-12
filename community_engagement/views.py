from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import BeneficiaryCompliance, BeneficiaryStatusUpdate, ComplianceTag, ActivityType
from beneficiaries.models import Beneficiary, HouseholdMember
from .forms import ComplianceTagForm, BeneficiaryStatusUpdateForm, HouseholdMemberForm
from accounts.decorators import role_required
from accounts.models import UserRole


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def cec_dashboard(request):
    """CEC Dashboard"""
    user = request.user
    
    # Get records created by current user (unless super user)
    if user.is_super_user:
        compliance_tags = BeneficiaryCompliance.objects.all()
        status_updates = BeneficiaryStatusUpdate.objects.all()
        household_members = HouseholdMember.objects.all()
    else:
        compliance_tags = BeneficiaryCompliance.objects.filter(tagged_by=user)
        status_updates = BeneficiaryStatusUpdate.objects.filter(updated_by=user)
        household_members = HouseholdMember.objects.filter(created_by=user)
    
    # Statistics
    today = timezone.now().date()
    this_month_start = today.replace(day=1)
    
    stats = {
        'total_compliance_tags': compliance_tags.count(),
        'today_tags': compliance_tags.filter(activity_date=today).count(),
        'this_month_tags': compliance_tags.filter(activity_date__gte=this_month_start).count(),
        'present_count': compliance_tags.filter(compliance_tag='PRESENT').count(),
        'absent_count': compliance_tags.filter(compliance_tag='ABSENT').count(),
        'total_status_updates': status_updates.count(),
        'total_household_members': household_members.count(),
    }
    
    # Recent activities
    recent_compliance = compliance_tags.order_by('-activity_date', '-tagged_at')[:10]
    
    context = {
        'stats': stats,
        'recent_compliance': recent_compliance,
    }
    return render(request, 'community_engagement/dashboard.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def tag_compliance(request, tag_id=None):
    """Tag beneficiaries' compliance (absent/present)"""
    if tag_id:
        compliance_tag = get_object_or_404(BeneficiaryCompliance, pk=tag_id)
        if request.method == 'POST':
            form = ComplianceTagForm(request.POST, instance=compliance_tag)
            if form.is_valid():
                tag = form.save(commit=False)
                tag.tagged_by = request.user
                tag.save()
                messages.success(request, f'Compliance tag updated successfully for {tag.beneficiary.full_name}')
                return redirect('community_engagement:list_compliance')
        else:
            form = ComplianceTagForm(instance=compliance_tag)
    else:
        if request.method == 'POST':
            form = ComplianceTagForm(request.POST)
            if form.is_valid():
                tag = form.save(commit=False)
                tag.tagged_by = request.user
                tag.save()
                messages.success(request, f'Compliance tagged successfully for {tag.beneficiary.full_name}')
                return redirect('community_engagement:list_compliance')
        else:
            form = ComplianceTagForm()
    
    context = {
        'form': form,
        'page_title': 'Tag Beneficiary Compliance',
        'tag_id': tag_id
    }
    return render(request, 'community_engagement/tag_compliance.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def list_compliance(request):
    """List all compliance tags"""
    user = request.user
    
    if user.is_super_user:
        tags = BeneficiaryCompliance.objects.all()
    else:
        tags = BeneficiaryCompliance.objects.filter(tagged_by=user)
    
    # Search and filters
    search_query = request.GET.get('search', '')
    tag_filter = request.GET.get('tag', '')
    activity_type_filter = request.GET.get('activity_type', '')
    date_filter = request.GET.get('date', '')
    
    if search_query:
        tags = tags.filter(
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query) |
            Q(activity_name__icontains=search_query)
        )
    
    if tag_filter:
        tags = tags.filter(compliance_tag=tag_filter)
    
    if activity_type_filter:
        tags = tags.filter(activity_type=activity_type_filter)
    
    if date_filter:
        tags = tags.filter(activity_date=date_filter)
    
    # Pagination
    paginator = Paginator(tags.order_by('-activity_date', '-tagged_at'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'tags': page_obj,
        'search_query': search_query,
        'tag_filter': tag_filter,
        'activity_type_filter': activity_type_filter,
        'date_filter': date_filter,
    }
    return render(request, 'community_engagement/list_compliance.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def update_beneficiary_status_qualifications(request):
    """Update beneficiary status and qualifications (DOLE/TESDA)"""
    if request.method == 'POST':
        form = BeneficiaryStatusUpdateForm(request.POST)
        if form.is_valid():
            beneficiary = form.cleaned_data['beneficiary']
            new_status = form.cleaned_data['new_status']
            dole_qualified = form.cleaned_data['dole_qualified']
            tesda_qualified = form.cleaned_data['tesda_qualified']
            status_change_reason = form.cleaned_data['status_change_reason']
            notes = form.cleaned_data.get('notes', '')
            
            # Record previous values
            previous_status = beneficiary.status
            dole_qualified_before = beneficiary.dole_qualified
            tesda_qualified_before = beneficiary.tesda_qualified
            
            # Update beneficiary
            beneficiary.status = new_status
            beneficiary.dole_qualified = dole_qualified
            beneficiary.tesda_qualified = tesda_qualified
            beneficiary.updated_by = request.user
            beneficiary.save()
            
            # Create status update record
            BeneficiaryStatusUpdate.objects.create(
                beneficiary=beneficiary,
                previous_status=previous_status,
                new_status=new_status,
                status_change_reason=status_change_reason,
                dole_qualified_before=dole_qualified_before,
                dole_qualified_after=dole_qualified,
                tesda_qualified_before=tesda_qualified_before,
                tesda_qualified_after=tesda_qualified,
                updated_by=request.user,
                notes=notes
            )
            
            messages.success(request, f'Beneficiary status and qualifications updated successfully for {beneficiary.full_name}')
            return redirect('community_engagement:update_status_qualifications')
    else:
        form = BeneficiaryStatusUpdateForm()
    
    context = {
        'form': form,
        'page_title': 'Update Beneficiary Status & Qualifications'
    }
    return render(request, 'community_engagement/update_status_qualifications.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def add_household_member(request, member_id=None):
    """Add household member for skills profiling"""
    if member_id:
        member = get_object_or_404(HouseholdMember, pk=member_id)
        if request.method == 'POST':
            form = HouseholdMemberForm(request.POST, instance=member)
            if form.is_valid():
                household_member = form.save(commit=False)
                household_member.created_by = request.user
                household_member.save()
                messages.success(request, f'Household member updated successfully: {household_member.first_name} {household_member.last_name}')
                return redirect('community_engagement:list_household_members')
        else:
            form = HouseholdMemberForm(instance=member)
    else:
        if request.method == 'POST':
            form = HouseholdMemberForm(request.POST)
            if form.is_valid():
                household_member = form.save(commit=False)
                household_member.created_by = request.user
                household_member.save()
                messages.success(request, f'Household member added successfully: {household_member.first_name} {household_member.last_name}')
                return redirect('community_engagement:list_household_members')
        else:
            form = HouseholdMemberForm()
    
    context = {
        'form': form,
        'page_title': 'Add Household Member',
        'member_id': member_id
    }
    return render(request, 'community_engagement/add_household_member.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CEC)
def list_household_members(request):
    """List all household members"""
    user = request.user
    
    if user.is_super_user:
        members = HouseholdMember.objects.all()
    else:
        members = HouseholdMember.objects.filter(created_by=user)
    
    # Search
    search_query = request.GET.get('search', '')
    beneficiary_filter = request.GET.get('beneficiary', '')
    
    if search_query:
        members = members.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(beneficiary__first_name__icontains=search_query) |
            Q(beneficiary__last_name__icontains=search_query) |
            Q(beneficiary__beneficiary_id__icontains=search_query)
        )
    
    if beneficiary_filter:
        members = members.filter(beneficiary_id=beneficiary_filter)
    
    # Pagination
    paginator = Paginator(members.order_by('-created_at'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'members': page_obj,
        'search_query': search_query,
        'beneficiary_filter': beneficiary_filter,
    }
    return render(request, 'community_engagement/list_household_members.html', context)
