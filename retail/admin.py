from django.contrib import admin
from .models import Retailer, RedemptionRecord, SettlementReport


@admin.register(Retailer)
class RetailerAdmin(admin.ModelAdmin):
    list_display = ('retailer_name', 'owner_name', 'barangay', 'city_municipality', 'is_active', 'created_at')
    list_filter = ('is_active', 'province', 'city_municipality', 'barangay')
    search_fields = ('retailer_name', 'owner_name', 'business_permit_number', 'tin_number', 'barangay')


@admin.register(RedemptionRecord)
class RedemptionRecordAdmin(admin.ModelAdmin):
    list_display = ('beneficiary', 'retailer', 'redemption_date', 'amount', 'status', 'recorded_by', 'recorded_at')
    list_filter = ('status', 'redemption_date', 'retailer')
    search_fields = ('beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name', 'voucher_code')
    date_hierarchy = 'redemption_date'


@admin.register(SettlementReport)
class SettlementReportAdmin(admin.ModelAdmin):
    list_display = ('retailer', 'report_period_start', 'report_period_end', 'total_redemptions', 'total_amount', 'is_settled', 'generated_at')
    list_filter = ('is_settled', 'generated_by')
    date_hierarchy = 'report_period_end'
