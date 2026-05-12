"""
Super User/Administrator Views
Based on the USER ADMIN flowchart
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from datetime import datetime, timedelta
from .decorators import super_user_required
from .models import User, UserRole
from beneficiaries.models import Beneficiary

try:
    from beneficiaries.models import Beneficiary, BeneficiaryCategory, ArchiveReason, ApprovalNotification
    from compliance.models import ComplianceRecord
    from retail.models import Retailer
except ImportError:
    pass


@login_required
@super_user_required
def admin_dashboard(request):
    """Super User Admin Dashboard"""
    context = {}
    
    try:
        # Statistics
        context.update({
            'total_users': User.objects.count(),
            'total_beneficiaries': Beneficiary.objects.count(),
            'active_beneficiaries': Beneficiary.objects.filter(status='ACTIVE', is_archived=False).count(),
            'archived_beneficiaries': Beneficiary.objects.filter(is_archived=True).count(),
            'total_retailers': Retailer.objects.filter(is_active=True).count(),
            
            # Category counts
            'pwd_count': Beneficiary.objects.filter(is_pwd=True, is_archived=False).count(),
            'senior_citizen_count': Beneficiary.objects.filter(is_senior_citizen=True, is_archived=False).count(),
            'solo_parent_count': Beneficiary.objects.filter(is_solo_parent=True, is_archived=False).count(),
            'four_ps_count': Beneficiary.objects.filter(is_4ps=True, is_archived=False).count(),
            
            # Pending approvals
            'pending_swo_approvals': ApprovalNotification.objects.filter(
                approval_type='SWO',
                status='PENDING'
            ).count(),
            'pending_compliance_approvals': ApprovalNotification.objects.filter(
                approval_type='COMPLIANCE',
                status='PENDING'
            ).count(),
            
            # Untagged/mistagged
            'untagged_count': Beneficiary.objects.filter(
                Q(category='NONE') | Q(category=''),
                is_archived=False
            ).count(),
            'mistagged_count': Beneficiary.objects.filter(
                is_archived=False
            ).exclude(
                Q(is_pwd=False) & Q(is_senior_citizen=False) & Q(is_solo_parent=False) & 
                Q(is_4ps=False) & Q(is_well_off=False) & Q(is_deceased=False)
            ).filter(category='NONE').count(),
        })
    except Exception as e:
        pass
    
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
@super_user_required
def manage_users(request):
    """Add and manage user accounts"""
    users = User.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(employee_id__icontains=search_query)
        )
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    # Pagination
    paginator = Paginator(users.order_by('-date_joined'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'users': page_obj,
        'search_query': search_query,
        'role_filter': role_filter,
        'roles': UserRole.choices,
    }
    return render(request, 'accounts/manage_users.html', context)


@login_required
@super_user_required
def add_user(request):
    """Add a new user account"""
    from .forms import UserForm
    
    if request.method == 'POST':
        form = UserForm(request.POST, is_edit=False)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" created successfully.')
            return redirect('accounts:manage_users')
    else:
        form = UserForm(is_edit=False)
    
    context = {
        'form': form,
        'page_title': 'Add New User',
    }
    return render(request, 'accounts/add_edit_user.html', context)


@login_required
@super_user_required
def edit_user(request, user_id):
    """Edit an existing user account"""
    from .forms import UserForm
    
    user = get_object_or_404(User, pk=user_id)
    
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user, is_edit=True)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'User "{user.username}" updated successfully.')
            return redirect('accounts:manage_users')
    else:
        form = UserForm(instance=user, is_edit=True)
    
    context = {
        'form': form,
        'user': user,
        'page_title': f'Edit User: {user.username}',
    }
    return render(request, 'accounts/add_edit_user.html', context)


@login_required
@super_user_required
def manage_retailers(request):
    """Add and manage retailer information"""
    from retail.models import Retailer
    
    from retail.forms import RetailerForm
    
    if request.method == 'POST':
        form = RetailerForm(request.POST)
        if form.is_valid():
            retailer = form.save(commit=False)
            retailer.created_by = request.user
            retailer.save()
            messages.success(request, f'Retailer "{retailer.retailer_name}" added successfully')
            return redirect('accounts:manage_retailers')
    else:
        form = RetailerForm()
    
    retailers = Retailer.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        retailers = retailers.filter(
            Q(retailer_name__icontains=search_query) |
            Q(owner_name__icontains=search_query) |
            Q(barangay__icontains=search_query) |
            Q(business_permit_number__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(retailers.order_by('retailer_name'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'retailers': page_obj,
        'search_query': search_query,
        'form': form,
    }
    return render(request, 'accounts/manage_retailers.html', context)


@login_required
@super_user_required
def manage_beneficiaries(request):
    """Add qualified beneficiaries"""
    beneficiaries = Beneficiary.objects.filter(is_archived=False)
    
    # Search and filters
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    
    if search_query:
        beneficiaries = beneficiaries.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(beneficiary_id__icontains=search_query) |
            Q(barangay__icontains=search_query)
        )
    
    if status_filter:
        beneficiaries = beneficiaries.filter(status=status_filter)
    
    if category_filter:
        beneficiaries = beneficiaries.filter(category=category_filter)
    
    # Pagination
    paginator = Paginator(beneficiaries.order_by('-date_registered'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'beneficiaries': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
        'categories': BeneficiaryCategory.choices,
    }
    return render(request, 'accounts/manage_beneficiaries.html', context)


@login_required
@super_user_required
def edit_beneficiary(request, beneficiary_id):
    """Edit an existing beneficiary"""
    from .forms import BeneficiaryForm
    from beneficiaries.models import BeneficiaryChangeHistory
    
    beneficiary = get_object_or_404(Beneficiary, pk=beneficiary_id)
    original_beneficiary = Beneficiary.objects.get(pk=beneficiary_id)  # Get original before changes
    
    if request.method == 'POST':
        form = BeneficiaryForm(request.POST, instance=beneficiary)
        if form.is_valid():
            # Track changes before saving
            changed_fields = []
            
            # Track status changes
            if original_beneficiary.status != form.cleaned_data.get('status'):
                old_status = original_beneficiary.get_status_display()
                new_status = beneficiary.get_status_display() if hasattr(beneficiary, 'get_status_display') else form.cleaned_data.get('status')
                # Update beneficiary status first to get correct display
                beneficiary.status = form.cleaned_data.get('status')
                new_status = beneficiary.get_status_display()
                beneficiary.track_change(
                    change_type='STATUS',
                    field_name='status',
                    old_value=old_status,
                    new_value=new_status,
                    description=f'Status changed from {old_status} to {new_status}',
                    changed_by=request.user
                )
            
            # Track tag/category changes
            tag_fields = {
                'category': ('TAG', 'Category'),
                'is_pwd': ('TAG', 'PWD Tag'),
                'is_senior_citizen': ('TAG', 'Senior Citizen Tag'),
                'is_solo_parent': ('TAG', 'Solo Parent Tag'),
                'is_4ps': ('TAG', '4Ps Tag'),
                'is_well_off': ('TAG', 'Well-off Tag'),
                'is_deceased': ('TAG', 'Deceased Tag'),
            }
            
            for field_name, (change_type, display_name) in tag_fields.items():
                old_val = getattr(original_beneficiary, field_name)
                new_val = form.cleaned_data.get(field_name)
                if old_val != new_val:
                    old_display = str(old_val)
                    new_display = str(new_val)
                    if field_name == 'category':
                        old_display = original_beneficiary.get_category_display()
                        # Update beneficiary category first to get correct display
                        beneficiary.category = new_val
                        new_display = beneficiary.get_category_display()
                    beneficiary.track_change(
                        change_type=change_type,
                        field_name=field_name,
                        old_value=old_display,
                        new_value=new_display,
                        description=f'{display_name} changed from {old_display} to {new_display}',
                        changed_by=request.user
                    )
            
            # Track other field changes
            tracked_fields = [
                'first_name', 'middle_name', 'last_name', 'suffix',
                'date_of_birth', 'gender', 'civil_status',
                'phone_number', 'email',
                'house_number', 'street', 'barangay', 'city_municipality', 'province', 'region',
                'dole_qualified', 'tesda_qualified',
            ]
            
            for field_name in tracked_fields:
                old_val = getattr(original_beneficiary, field_name)
                new_val = form.cleaned_data.get(field_name)
                if old_val != new_val:
                    change_type = 'PERSONAL_INFO' if field_name in ['first_name', 'middle_name', 'last_name', 'suffix', 'date_of_birth', 'gender', 'civil_status', 'phone_number', 'email'] else 'ADDRESS' if field_name in ['house_number', 'street', 'barangay', 'city_municipality', 'province', 'region'] else 'QUALIFICATION'
                    beneficiary.track_change(
                        change_type=change_type,
                        field_name=field_name.replace('_', ' ').title(),
                        old_value=str(old_val) if old_val else None,
                        new_value=str(new_val) if new_val else None,
                        description=f'{field_name.replace("_", " ").title()} updated',
                        changed_by=request.user
                    )
            
            beneficiary = form.save(commit=False)
            beneficiary.updated_by = request.user
            beneficiary.save()
            messages.success(request, f'Beneficiary "{beneficiary.full_name}" updated successfully.')
            return redirect('accounts:manage_beneficiaries')
    else:
        form = BeneficiaryForm(instance=beneficiary)
    
    context = {
        'form': form,
        'beneficiary': beneficiary,
        'page_title': f'Edit Beneficiary: {beneficiary.full_name}',
    }
    return render(request, 'accounts/edit_beneficiary.html', context)


@login_required
@super_user_required
def generate_attendance_nes(request):
    """Generate Attendance For NES (Nutrition Education Session)"""
    if request.method == 'POST':
        activity_date = request.POST.get('activity_date')
        activity_type = request.POST.get('activity_type', 'NES - Nutrition Education Session')
        
        if not activity_date:
            messages.error(request, 'Please select an activity date')
            return redirect('accounts:generate_attendance_nes')
        
        try:
            activity_date = datetime.strptime(activity_date, '%Y-%m-%d').date()
        except:
            messages.error(request, 'Invalid date format')
            return redirect('accounts:generate_attendance_nes')
        
        # Get active beneficiaries
        beneficiaries = Beneficiary.objects.filter(
            status='ACTIVE',
            is_archived=False
        ).order_by('last_name', 'first_name')
        
        context = {
            'activity_date': activity_date,
            'activity_type': activity_type,
            'beneficiaries': beneficiaries,
            'total_count': beneficiaries.count(),
        }
        return render(request, 'accounts/generate_attendance_nes.html', context)
    
    # GET request - show form
    today = timezone.now().date()
    context = {
        'default_date': today,
    }
    return render(request, 'accounts/generate_attendance_nes_form.html', context)


@login_required
@super_user_required
def generate_statistics(request):
    """Generate statistics for PWD, Senior Citizen, Solo Parents"""
    try:
        # Category statistics
        stats = {
            'pwd': Beneficiary.objects.filter(is_pwd=True, is_archived=False).count(),
            'senior_citizen': Beneficiary.objects.filter(is_senior_citizen=True, is_archived=False).count(),
            'solo_parent': Beneficiary.objects.filter(is_solo_parent=True, is_archived=False).count(),
            'four_ps': Beneficiary.objects.filter(is_4ps=True, is_archived=False).count(),
            'well_off': Beneficiary.objects.filter(is_well_off=True, is_archived=False).count(),
            'deceased': Beneficiary.objects.filter(is_deceased=True, is_archived=False).count(),
            'total_active': Beneficiary.objects.filter(status='ACTIVE', is_archived=False).count(),
        }
        
        # Breakdown by barangay
        barangay_stats = Beneficiary.objects.filter(
            is_archived=False
        ).values('barangay').annotate(
            total=Count('id'),
            pwd=Count('id', filter=Q(is_pwd=True)),
            senior=Count('id', filter=Q(is_senior_citizen=True)),
            solo_parent=Count('id', filter=Q(is_solo_parent=True)),
        ).order_by('barangay')
        
        context = {
            'stats': stats,
            'barangay_stats': barangay_stats,
        }
        return render(request, 'accounts/generate_statistics.html', context)
    except Exception as e:
        messages.error(request, f'Error generating statistics: {str(e)}')
        return redirect('accounts:admin_dashboard')


@login_required
@super_user_required
def archive_management(request):
    """Archive Management - View and manage archived beneficiaries"""
    # Get filters
    archive_reason_filter = request.GET.get('archive_reason', '')
    search_query = request.GET.get('search', '')
    
    archived = Beneficiary.objects.filter(is_archived=True)
    
    if search_query:
        archived = archived.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(beneficiary_id__icontains=search_query)
        )
    
    if archive_reason_filter:
        archived = archived.filter(archive_reason=archive_reason_filter)
    
    # Pagination
    paginator = Paginator(archived.order_by('-archived_at'), 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'archived': page_obj,
        'search_query': search_query,
        'archive_reason_filter': archive_reason_filter,
        'archive_reasons': ArchiveReason.choices,
    }
    return render(request, 'accounts/archive_management.html', context)


@login_required
@super_user_required
def untagged_mistagged(request):
    """Manage Untagged/Mistagged Beneficiaries"""
    # Untagged: No category assigned
    untagged = Beneficiary.objects.filter(
        Q(category='NONE') | Q(category=''),
        is_archived=False
    )
    
    # Mistagged: Has flags but category is NONE
    mistagged = Beneficiary.objects.filter(
        is_archived=False
    ).filter(
        Q(is_pwd=True) | Q(is_senior_citizen=True) | Q(is_solo_parent=True) |
        Q(is_4ps=True) | Q(is_well_off=True) | Q(is_deceased=True)
    ).filter(category='NONE')
    
    context = {
        'untagged': untagged[:50],  # Limit display
        'mistagged': mistagged[:50],
        'untagged_count': untagged.count(),
        'mistagged_count': mistagged.count(),
    }
    return render(request, 'accounts/untagged_mistagged.html', context)


@login_required
@super_user_required
def approve_notifications(request):
    """Approve notifications from SWO and Compliance"""
    # Get filter type
    filter_type = request.GET.get('type', '')
    
    # Get pending notifications
    swo_notifications = ApprovalNotification.objects.filter(
        approval_type='SWO',
        status='PENDING'
    ).order_by('-requested_at')
    
    compliance_notifications = ApprovalNotification.objects.filter(
        approval_type='COMPLIANCE',
        status='PENDING'
    ).order_by('-requested_at')
    
    # Filter based on type parameter
    if filter_type == 'swo':
        compliance_notifications = []
    elif filter_type == 'compliance':
        swo_notifications = []
    # 'all' shows both, which is the default
    
    context = {
        'swo_notifications': swo_notifications,
        'compliance_notifications': compliance_notifications,
    }
    return render(request, 'accounts/approve_notifications.html', context)


@login_required
@super_user_required
def process_approval(request, notification_id):
    """Process approval or rejection of a notification"""
    notification = get_object_or_404(ApprovalNotification, pk=notification_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')  # 'approve' or 'reject'
        notes = request.POST.get('notes', '')
        
        if action == 'approve':
            notification.status = 'APPROVED'
            notification.approved_by = request.user
            notification.approved_at = timezone.now()
            notification.approval_notes = notes
            
            # Archive the beneficiary if approved
            if notification.beneficiary:
                notification.beneficiary.is_archived = True
                notification.beneficiary.archived_at = timezone.now()
                notification.beneficiary.archived_by = request.user
                # Set archive reason based on approval type
                if notification.approval_type == 'SWO':
                    notification.beneficiary.archive_reason = ArchiveReason.SWO_APPROVED
                elif notification.approval_type == 'COMPLIANCE':
                    notification.beneficiary.archive_reason = ArchiveReason.COMPLIANCE_APPROVED
                else:
                    notification.beneficiary.archive_reason = ArchiveReason.OTHER
                notification.beneficiary.status = 'ARCHIVED'
                notification.beneficiary.save()
            
            notification.save()
            messages.success(request, 'Notification approved and beneficiary archived successfully.')
        elif action == 'reject':
            notification.status = 'REJECTED'
            notification.approved_by = request.user
            notification.approved_at = timezone.now()
            notification.approval_notes = notes
            notification.save()
            messages.success(request, 'Notification rejected.')
        
        return redirect('accounts:approve_notifications')
    
    context = {
        'notification': notification,
    }
    return render(request, 'accounts/process_approval.html', context)


@login_required
@super_user_required
def tag_beneficiaries(request):
    """Tag beneficiaries (4Ps, Well-off, Deceased)"""
    if request.method == 'POST':
        beneficiary_id = request.POST.get('beneficiary_id')
        tags = request.POST.getlist('tags')  # List of tags
        
        try:
            beneficiary = Beneficiary.objects.get(beneficiary_id=beneficiary_id)
            
            # Update tags
            beneficiary.is_4ps = '4ps' in tags
            beneficiary.is_well_off = 'well_off' in tags
            beneficiary.is_deceased = 'deceased' in tags
            
            # Update category based on tags
            if beneficiary.is_deceased:
                beneficiary.category = BeneficiaryCategory.DECEASED
                beneficiary.status = 'ARCHIVED'
                beneficiary.is_archived = True
                beneficiary.archived_at = timezone.now()
                beneficiary.archived_by = request.user
                beneficiary.archive_reason = ArchiveReason.TAGGED_CATEGORY
            elif beneficiary.is_well_off:
                beneficiary.category = BeneficiaryCategory.WELL_OFF
                beneficiary.status = 'ARCHIVED'
                beneficiary.is_archived = True
                beneficiary.archived_at = timezone.now()
                beneficiary.archived_by = request.user
                beneficiary.archive_reason = ArchiveReason.TAGGED_CATEGORY
            elif beneficiary.is_4ps:
                beneficiary.category = BeneficiaryCategory.FOUR_PS
            
            beneficiary.updated_by = request.user
            beneficiary.save()
            
            messages.success(request, f'Tags updated successfully for {beneficiary.full_name}')
            return redirect('accounts:tag_beneficiaries')
            
        except Beneficiary.DoesNotExist:
            messages.error(request, 'Beneficiary not found')
    
    # GET request - show form and list
    beneficiaries = Beneficiary.objects.filter(is_archived=False).order_by('last_name', 'first_name')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        beneficiaries = beneficiaries.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(beneficiary_id__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(beneficiaries, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'beneficiaries': page_obj,
        'search_query': search_query,
    }
    return render(request, 'accounts/tag_beneficiaries.html', context)

