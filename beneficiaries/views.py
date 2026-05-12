from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Beneficiary, HouseholdMember, BeneficiaryChangeHistory
from accounts.decorators import role_required, super_user_required
from accounts.models import UserRole


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO, UserRole.CEC)
def beneficiary_list(request):
    """List all beneficiaries"""
    beneficiaries = Beneficiary.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        beneficiaries = beneficiaries.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(beneficiary_id__icontains=search_query) |
            Q(barangay__icontains=search_query)
        )
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        beneficiaries = beneficiaries.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(beneficiaries, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'beneficiaries': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }
    return render(request, 'beneficiaries/list.html', context)


@login_required
@role_required(UserRole.SUPER_USER, UserRole.SWO, UserRole.CEC)
def beneficiary_detail(request, pk):
    """View beneficiary details"""
    beneficiary = get_object_or_404(Beneficiary, pk=pk)
    household_members = beneficiary.household_members.all()
    
    # Get change history (for admins)
    change_history = None
    is_admin = request.user.role == UserRole.SUPER_USER
    if is_admin:
        change_history = BeneficiaryChangeHistory.objects.filter(beneficiary=beneficiary).order_by('-changed_at')[:50]
    
    # Get status changes
    status_changes = None
    tag_changes = None
    if is_admin and change_history:
        status_changes = change_history.filter(change_type='STATUS')
        tag_changes = change_history.filter(change_type='TAG')
    
    context = {
        'beneficiary': beneficiary,
        'household_members': household_members,
        'change_history': change_history,
        'status_changes': status_changes,
        'tag_changes': tag_changes,
        'is_admin': is_admin,
    }
    return render(request, 'beneficiaries/detail.html', context)
