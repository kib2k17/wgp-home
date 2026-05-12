from django.contrib import admin
from .models import Grievance, GrievanceReport


@admin.register(Grievance)
class GrievanceAdmin(admin.ModelAdmin):
    list_display = ('grievance_type', 'subject', 'beneficiary', 'complainant_name', 'status', 'referral_status', 'recorded_by', 'recorded_at')
    list_filter = ('grievance_type', 'status', 'referral_status', 'recorded_at')
    search_fields = ('subject', 'description', 'beneficiary__beneficiary_id', 'complainant_name', 'complainant_contact')
    readonly_fields = ('recorded_at', 'updated_at', 'resolved_at')
    date_hierarchy = 'recorded_at'


@admin.register(GrievanceReport)
class GrievanceReportAdmin(admin.ModelAdmin):
    list_display = ('report_date', 'report_period_start', 'report_period_end', 'total_grievances', 'pending_count', 'resolved_count', 'generated_by', 'generated_at')
    list_filter = ('report_date', 'generated_by')
    date_hierarchy = 'report_date'
