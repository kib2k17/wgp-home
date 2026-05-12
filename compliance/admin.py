from django.contrib import admin
from .models import ComplianceRecord, ComplianceReport


@admin.register(ComplianceRecord)
class ComplianceRecordAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'activity_date', 'activity_type', 'status', 'is_absent', 'is_approved', 'recorded_by', 'recorded_at')
    list_filter = ('status', 'is_absent', 'absence_reason', 'is_approved', 'is_corrected', 'activity_type', 'activity_date')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name', 'activity_type')
    readonly_fields = ('recorded_at', 'updated_at')
    date_hierarchy = 'activity_date'


@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    list_display = ('report_date', 'report_period_start', 'report_period_end', 'total_beneficiaries', 'present_count', 'absent_count', 'generated_by', 'generated_at')
    list_filter = ('report_date', 'generated_by')
    date_hierarchy = 'report_date'
