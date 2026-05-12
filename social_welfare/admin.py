from django.contrib import admin
from .models import HouseholdVisit, CaseManagementPlan, ExemptionRequest


@admin.register(HouseholdVisit)
class HouseholdVisitAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'visit_date', 'visit_type', 'visited_by', 'follow_up_required', 'recorded_at')
    list_filter = ('visit_type', 'follow_up_required', 'visit_date', 'visited_by')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name')
    readonly_fields = ('recorded_at', 'updated_at')
    date_hierarchy = 'visit_date'


@admin.register(CaseManagementPlan)
class CaseManagementPlanAdmin(admin.ModelAdmin):
    list_display = ('plan_title', 'beneficiary', 'start_date', 'target_completion_date', 'is_active', 'is_completed', 'created_by', 'created_at')
    list_filter = ('is_active', 'is_completed', 'start_date', 'created_by')
    search_fields = ('plan_title', 'beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'start_date'


@admin.register(ExemptionRequest)
class ExemptionRequestAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'request_reason', 'status', 'validated_by', 'validated_at', 'requested_at')
    list_filter = ('status', 'requested_at', 'validated_by')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name', 'request_reason')
    readonly_fields = ('requested_at', 'updated_at')
    date_hierarchy = 'requested_at'
