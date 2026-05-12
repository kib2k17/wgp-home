from django.contrib import admin
from .models import BeneficiaryCompliance, BeneficiaryStatusUpdate


@admin.register(BeneficiaryCompliance)
class BeneficiaryComplianceAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'activity_date', 'activity_name', 'activity_type', 'compliance_tag', 'tagged_by', 'tagged_at')
    list_filter = ('compliance_tag', 'activity_type', 'activity_date', 'tagged_by')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name', 'activity_name')
    readonly_fields = ('tagged_at', 'updated_at')
    date_hierarchy = 'activity_date'


@admin.register(BeneficiaryStatusUpdate)
class BeneficiaryStatusUpdateAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'previous_status', 'new_status', 'updated_by', 'updated_at')
    list_filter = ('new_status', 'updated_at', 'updated_by')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name')
    readonly_fields = ('updated_at',)
    date_hierarchy = 'updated_at'
