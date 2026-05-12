from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.views.generic import TemplateView, RedirectView
from django.db.models import Count, Q, Sum
from django.utils import timezone
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
import os
from datetime import datetime
from decimal import Decimal
from .models import User, UserRole
from .decorators import role_required

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

# Import models from other apps for dashboard statistics
try:
    from beneficiaries.models import Beneficiary, BeneficiaryStatus
    from compliance.models import ComplianceRecord, AttendanceStatus, AbsenceReason
    from retail.models import RedemptionRecord, Retailer, RedemptionStatus
    from grievances.models import Grievance, GrievanceStatus, GrievanceType
    from social_welfare.models import HouseholdVisit
    from community_engagement.models import (
        BeneficiaryCompliance,
        BeneficiaryStatusUpdate,
        ComplianceTag,
        ActivityType,
    )
    from beneficiaries.models import HouseholdMember
except ImportError:
    pass


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().username}!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Invalid username or password. Please try again.')
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    next_page = 'accounts:login'
    http_method_names = ['get', 'post']  # Allow both GET and POST requests
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.success(request, 'You have been logged out successfully.')
        return super().dispatch(request, *args, **kwargs)
    
    def get_next_page(self):
        """Always redirect to login page after logout"""
        return self.next_page


def home_redirect(request):
    """Redirect root URL to appropriate page based on authentication status"""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    else:
        return redirect('accounts:login')


@login_required
def dashboard(request):
    """Role-based dashboard view"""
    user = request.user
    context = {}
    
    try:
        if user.is_super_user:
            # Super User Dashboard - Overall statistics
            try:
                context.update({
                    'total_beneficiaries': Beneficiary.objects.count(),
                    'active_beneficiaries': Beneficiary.objects.filter(status='ACTIVE').count(),
                    'frozen_beneficiaries': Beneficiary.objects.filter(status='FROZEN').count(),
                    'total_compliance_records': ComplianceRecord.objects.count(),
                    'pending_approvals': ComplianceRecord.objects.filter(is_approved=False).count(),
                    'total_redemptions': RedemptionRecord.objects.count(),
                    'total_retailers': Retailer.objects.filter(is_active=True).count(),
                    'total_grievances': Grievance.objects.count(),
                    'pending_grievances': Grievance.objects.filter(status='PENDING').count(),
                    'total_visits': HouseholdVisit.objects.count(),
                    'recent_activities': get_recent_activities(),
                })
            except:
                pass
        elif user.is_cvo:
            # CVO Dashboard
            try:
                context.update({
                    'total_compliance_records': ComplianceRecord.objects.filter(recorded_by=user).count(),
                    'pending_approvals': ComplianceRecord.objects.filter(recorded_by=user, is_approved=False).count(),
                    'today_records': ComplianceRecord.objects.filter(recorded_by=user, recorded_at__date=timezone.now().date()).count(),
                })
            except:
                pass
        elif user.is_rmo:
            # RMO Dashboard
            try:
                redemptions = RedemptionRecord.objects.filter(recorded_by=user)
                retailers = Retailer.objects.filter(is_active=True)

                total_counts = redemptions.aggregate(
                    total_amount=Sum("amount"),
                    total_count=Count("id"),
                    completed_amount=Sum("amount", filter=Q(status=RedemptionStatus.COMPLETED)),
                    pending_amount=Sum("amount", filter=Q(status=RedemptionStatus.PENDING)),
                    cancelled_amount=Sum("amount", filter=Q(status=RedemptionStatus.CANCELLED)),
                )

                today = timezone.now().date()
                today_amount = redemptions.filter(
                    redemption_date=today, status=RedemptionStatus.COMPLETED
                ).aggregate(sum=Sum("amount"))["sum"] or Decimal("0.00")

                completed_count = redemptions.filter(status=RedemptionStatus.COMPLETED).count()
                avg_amount = (
                    (total_counts["total_amount"] or Decimal("0.00")) / completed_count
                    if completed_count else Decimal("0.00")
                )

                top_retailers = (
                    redemptions.filter(status=RedemptionStatus.COMPLETED)
                    .values("retailer__retailer_name")
                    .annotate(total_amount=Sum("amount"), total_count=Count("id"))
                    .order_by("-total_amount")[:5]
                )

                context.update({
                    'rmo_stats': {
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
                    },
                    'rmo_recent_redemptions': redemptions.select_related("beneficiary", "retailer").order_by("-redemption_date", "-recorded_at")[:10],
                    'rmo_top_retailers': top_retailers,
                })
            except:
                pass
        elif user.is_cro:
            # CRO Dashboard
            try:
                cro_qs = Grievance.objects.filter(recorded_by=user)
                status_counts = cro_qs.values('status').annotate(total=Count('id'))
                status_map = {item['status']: item['total'] for item in status_counts}
                type_summary = cro_qs.values('grievance_type').annotate(total=Count('id'))

                context.update({
                    'cro_totals': {
                        'total': cro_qs.count(),
                        'pending': status_map.get(GrievanceStatus.PENDING, 0),
                        'in_progress': status_map.get(GrievanceStatus.IN_PROGRESS, 0),
                        'resolved': status_map.get(GrievanceStatus.RESOLVED, 0),
                        'closed': status_map.get(GrievanceStatus.CLOSED, 0),
                        'referred': status_map.get(GrievanceStatus.REFERRED, 0),
                    },
                    'cro_type_summary': type_summary,
                })
            except:
                pass
        elif user.is_swo:
            # SWO Dashboard
            try:
                from social_welfare.models import HouseholdVisit, ExemptionRequest, CaseManagementPlan
                from social_welfare.models import ExemptionStatus
                
                if user.is_super_user:
                    visits = HouseholdVisit.objects.all()
                    exemption_requests = ExemptionRequest.objects.all()
                    case_plans = CaseManagementPlan.objects.all()
                    frozen_beneficiaries = Beneficiary.objects.filter(status=BeneficiaryStatus.FROZEN)
                else:
                    visits = HouseholdVisit.objects.filter(visited_by=user)
                    exemption_requests = ExemptionRequest.objects.all()
                    case_plans = CaseManagementPlan.objects.filter(created_by=user)
                    frozen_beneficiaries = Beneficiary.objects.filter(status=BeneficiaryStatus.FROZEN, frozen_by=user)
                
                today = timezone.now().date()
                
                context.update({
                    'swo_stats': {
                        'total_visits': visits.count(),
                        'today_visits': visits.filter(visit_date=today).count(),
                        'pending_exemptions': exemption_requests.filter(status=ExemptionStatus.PENDING).count(),
                        'approved_exemptions': exemption_requests.filter(status=ExemptionStatus.APPROVED).count(),
                        'rejected_exemptions': exemption_requests.filter(status=ExemptionStatus.REJECTED).count(),
                        'active_case_plans': case_plans.filter(is_active=True, is_completed=False).count(),
                        'completed_case_plans': case_plans.filter(is_completed=True).count(),
                        'frozen_beneficiaries': frozen_beneficiaries.count(),
                        'follow_ups_required': visits.filter(follow_up_required=True, follow_up_date__gte=today).count(),
                    },
                })
            except Exception:
                pass
        elif user.is_cec:
            # CEC Dashboard
            try:
                from community_engagement.models import BeneficiaryCompliance, BeneficiaryStatusUpdate
                from beneficiaries.models import HouseholdMember
                
                if user.is_super_user:
                    compliance_tags = BeneficiaryCompliance.objects.all()
                    status_updates = BeneficiaryStatusUpdate.objects.all()
                    household_members = HouseholdMember.objects.all()
                else:
                    compliance_tags = BeneficiaryCompliance.objects.filter(tagged_by=user)
                    status_updates = BeneficiaryStatusUpdate.objects.filter(updated_by=user)
                    household_members = HouseholdMember.objects.filter(created_by=user)

                today = timezone.now().date()

                context.update({
                    'cec_stats': {
                        'total_compliance_tags': compliance_tags.count(),
                        'today_tags': compliance_tags.filter(activity_date=today).count(),
                        'present_count': compliance_tags.filter(compliance_tag='PRESENT').count(),
                        'absent_count': compliance_tags.filter(compliance_tag='ABSENT').count(),
                        'total_status_updates': status_updates.count(),
                        'total_household_members': household_members.count(),
                    },
                })
            except Exception:
                pass
    except Exception as e:
        # If models haven't been migrated yet, just show basic dashboard
        pass
    
    context['user_role'] = user.get_role_display()
    context['dashboard_title'] = f"{user.get_role_display()} Dashboard"
    
    return render(request, 'accounts/dashboard.html', context)


def get_recent_activities():
    """Helper function to get recent activities for super user dashboard"""
    from datetime import timedelta
    
    try:
        recent_date = timezone.now() - timedelta(days=7)
        return {
            'compliance_records': ComplianceRecord.objects.filter(recorded_at__gte=recent_date).count(),
            'redemptions': RedemptionRecord.objects.filter(recorded_at__gte=recent_date).count(),
            'grievances': Grievance.objects.filter(recorded_at__gte=recent_date).count(),
        }
    except:
        return {}


@login_required
@role_required(UserRole.SUPER_USER, UserRole.CVO)
def sync_data(request):
    """Sync data from Excel files - CVO Only"""
    if not PANDAS_AVAILABLE:
        messages.error(request, 'Excel processing is not available. Please install pandas and openpyxl: pip install pandas openpyxl')
        return render(request, 'accounts/sync.html', {'sync_type': request.GET.get('type', 'beneficiaries')})
    
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        sync_type = request.POST.get('sync_type', 'beneficiaries')
        
        # Validate file extension
        if not excel_file.name.endswith(('.xlsx', '.xls', '.xlsm')):
            messages.error(request, 'Please upload a valid Excel file (.xlsx, .xls, or .xlsm)')
            return render(request, 'accounts/sync.html', {'sync_type': sync_type})
        
        try:
            # Ensure temp directory exists
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp')
            os.makedirs(temp_dir, exist_ok=True)
            # Save uploaded file temporarily
            file_name = f"temp_{int(timezone.now().timestamp())}_{excel_file.name}"
            file_path = default_storage.save(f'temp/{file_name}', ContentFile(excel_file.read()))
            full_path = default_storage.path(file_path)
            
            # Process based on sync type
            if sync_type == 'beneficiaries':
                result = sync_beneficiaries(full_path, request.user)
            elif sync_type == 'compliance':
                result = sync_compliance(full_path, request.user)
            elif sync_type == 'redemptions':
                result = sync_redemptions(full_path, request.user)
            else:
                result = {'success': False, 'message': 'Invalid sync type'}
            
            # Clean up temporary file
            default_storage.delete(file_path)
            
            if result.get('success'):
                messages.success(request, result.get('message', 'Data synced successfully!'))
                if result.get('details'):
                    messages.info(request, result.get('details'))
            else:
                messages.error(request, result.get('message', 'Error syncing data'))
                
        except Exception as e:
            messages.error(request, f'Error processing file: {str(e)}')
    
    return render(request, 'accounts/sync.html', {
        'sync_type': request.GET.get('type', 'beneficiaries')
    })


def sync_beneficiaries(file_path, user):
    """Sync beneficiaries from Excel file"""
    try:
        df = pd.read_excel(file_path)
        
        # Expected columns (flexible mapping)
        required_columns = ['first_name', 'last_name', 'beneficiary_id']
        optional_columns = {
            'middle_name': 'middle_name',
            'date_of_birth': 'date_of_birth',
            'gender': 'gender',
            'phone_number': 'phone_number',
            'barangay': 'barangay',
            'city_municipality': 'city_municipality',
            'province': 'province',
            'status': 'status',
            'dole_qualified': 'dole_qualified',
            'tesda_qualified': 'tesda_qualified',
        }
        
        # Check if required columns exist
        df_columns = [col.lower().strip().replace(' ', '_') for col in df.columns]
        
        created_count = 0
        updated_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                # Map row data (case-insensitive)
                row_dict = {}
                for col in df.columns:
                    normalized_col = col.lower().strip().replace(' ', '_')
                    row_dict[normalized_col] = row[col] if pd.notna(row[col]) else None
                
                # Get beneficiary_id (required)
                beneficiary_id = str(row_dict.get('beneficiary_id', '')).strip()
                if not beneficiary_id:
                    error_count += 1
                    continue
                
                # Get or create beneficiary
                beneficiary, created = Beneficiary.objects.get_or_create(
                    beneficiary_id=beneficiary_id,
                    defaults={
                        'first_name': str(row_dict.get('first_name', '')).strip() or 'N/A',
                        'last_name': str(row_dict.get('last_name', '')).strip() or 'N/A',
                        'middle_name': str(row_dict.get('middle_name', '')).strip() if row_dict.get('middle_name') else None,
                        'phone_number': str(row_dict.get('phone_number', '')).strip() if row_dict.get('phone_number') else None,
                        'barangay': str(row_dict.get('barangay', '')).strip() or 'N/A',
                        'city_municipality': str(row_dict.get('city_municipality', '')).strip() or 'N/A',
                        'province': str(row_dict.get('province', '')).strip() or 'Caraga',
                        'region': str(row_dict.get('region', 'Caraga')).strip() or 'Caraga',
                        'gender': str(row_dict.get('gender', 'MALE')).strip().upper() or 'MALE',
                        'status': str(row_dict.get('status', 'ACTIVE')).strip().upper() or 'ACTIVE',
                        'created_by': user,
                        'updated_by': user,
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    # Update existing beneficiary
                    for key, value in row_dict.items():
                        if value and hasattr(beneficiary, key):
                            setattr(beneficiary, key, value)
                    beneficiary.updated_by = user
                    beneficiary.save()
                    updated_count += 1
                    
            except Exception as e:
                error_count += 1
                continue
        
        message = f'Successfully processed {len(df)} rows: {created_count} created, {updated_count} updated'
        if error_count > 0:
            message += f', {error_count} errors'
        
        return {
            'success': True,
            'message': message,
            'details': f'Created: {created_count}, Updated: {updated_count}, Errors: {error_count}'
        }
        
    except Exception as e:
        return {'success': False, 'message': f'Error reading Excel file: {str(e)}'}


def sync_compliance(file_path, user):
    """Sync compliance records from Excel file"""
    try:
        df = pd.read_excel(file_path)
        
        created_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                row_dict = {}
                for col in df.columns:
                    normalized_col = col.lower().strip().replace(' ', '_')
                    row_dict[normalized_col] = row[col] if pd.notna(row[col]) else None
                
                # Get beneficiary_id
                beneficiary_id = str(row_dict.get('beneficiary_id', '')).strip()
                if not beneficiary_id:
                    error_count += 1
                    continue
                
                beneficiary = Beneficiary.objects.filter(beneficiary_id=beneficiary_id).first()
                if not beneficiary:
                    error_count += 1
                    continue
                
                # Get activity date
                activity_date = row_dict.get('activity_date')
                if isinstance(activity_date, str):
                    try:
                        activity_date = datetime.strptime(activity_date, '%Y-%m-%d').date()
                    except:
                        activity_date = pd.to_datetime(activity_date).date()
                elif hasattr(activity_date, 'date'):
                    activity_date = activity_date.date()
                else:
                    activity_date = timezone.now().date()
                
                # Create compliance record
                ComplianceRecord.objects.create(
                    beneficiary=beneficiary,
                    activity_date=activity_date,
                    activity_type=str(row_dict.get('activity_type', 'Activity')).strip(),
                    status=str(row_dict.get('status', 'PRESENT')).strip().upper(),
                    is_absent=row_dict.get('status', '').upper() == 'ABSENT',
                    absence_reason=str(row_dict.get('absence_reason', '')).strip() or None,
                    recorded_by=user,
                )
                created_count += 1
                
            except Exception as e:
                error_count += 1
                continue
        
        message = f'Successfully processed {len(df)} rows: {created_count} created'
        if error_count > 0:
            message += f', {error_count} errors'
        
        return {
            'success': True,
            'message': message,
            'details': f'Created: {created_count}, Errors: {error_count}'
        }
        
    except Exception as e:
        return {'success': False, 'message': f'Error reading Excel file: {str(e)}'}


def sync_redemptions(file_path, user):
    """Sync redemption records from Excel file"""
    try:
        df = pd.read_excel(file_path)
        
        created_count = 0
        error_count = 0
        
        for index, row in df.iterrows():
            try:
                row_dict = {}
                for col in df.columns:
                    normalized_col = col.lower().strip().replace(' ', '_')
                    row_dict[normalized_col] = row[col] if pd.notna(row[col]) else None
                
                # Get beneficiary_id
                beneficiary_id = str(row_dict.get('beneficiary_id', '')).strip()
                if not beneficiary_id:
                    error_count += 1
                    continue
                
                beneficiary = Beneficiary.objects.filter(beneficiary_id=beneficiary_id).first()
                if not beneficiary:
                    error_count += 1
                    continue
                
                # Get retailer (optional, can be created if doesn't exist)
                retailer_name = str(row_dict.get('retailer_name', '')).strip()
                retailer = None
                if retailer_name:
                    retailer, _ = Retailer.objects.get_or_create(
                        retailer_name=retailer_name,
                        defaults={
                            'owner_name': str(row_dict.get('owner_name', retailer_name)).strip(),
                            'barangay': str(row_dict.get('retailer_barangay', beneficiary.barangay)).strip(),
                            'city_municipality': str(row_dict.get('retailer_city', beneficiary.city_municipality)).strip(),
                            'province': str(row_dict.get('retailer_province', beneficiary.province)).strip(),
                            'is_active': True,
                            'created_by': user,
                        }
                    )
                else:
                    # Use first active retailer or create default
                    retailer = Retailer.objects.filter(is_active=True).first()
                    if not retailer:
                        retailer = Retailer.objects.create(
                            retailer_name='Default Retailer',
                            owner_name='System',
                            barangay=beneficiary.barangay,
                            city_municipality=beneficiary.city_municipality,
                            province=beneficiary.province,
                            is_active=True,
                            created_by=user,
                        )
                
                # Get redemption date
                redemption_date = row_dict.get('redemption_date')
                if isinstance(redemption_date, str):
                    try:
                        redemption_date = datetime.strptime(redemption_date, '%Y-%m-%d').date()
                    except:
                        redemption_date = pd.to_datetime(redemption_date).date()
                elif hasattr(redemption_date, 'date'):
                    redemption_date = redemption_date.date()
                else:
                    redemption_date = timezone.now().date()
                
                # Create redemption record
                RedemptionRecord.objects.create(
                    beneficiary=beneficiary,
                    retailer=retailer,
                    redemption_date=redemption_date,
                    amount=float(row_dict.get('amount', 0)) or 0,
                    voucher_code=str(row_dict.get('voucher_code', '')).strip() or None,
                    status=str(row_dict.get('status', 'COMPLETED')).strip().upper(),
                    recorded_by=user,
                )
                created_count += 1
                
            except Exception as e:
                error_count += 1
                continue
        
        message = f'Successfully processed {len(df)} rows: {created_count} created'
        if error_count > 0:
            message += f', {error_count} errors'
        
        return {
            'success': True,
            'message': message,
            'details': f'Created: {created_count}, Errors: {error_count}'
        }
        
    except Exception as e:
        return {'success': False, 'message': f'Error reading Excel file: {str(e)}'}
