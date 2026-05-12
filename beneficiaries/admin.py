from django.contrib import admin
from .models import Beneficiary, HouseholdMember


@admin.register(Beneficiary)
class BeneficiaryAdmin(admin.ModelAdmin):
    list_display = ('beneficiary_id', 'full_name', 'status', 'barangay', 'city_municipality', 'date_registered')
    list_filter = ('status', 'province', 'city_municipality', 'barangay', 'dole_qualified', 'tesda_qualified')
    search_fields = ('beneficiary_id', 'first_name', 'last_name', 'middle_name', 'barangay', 'city_municipality')
    readonly_fields = ('date_registered', 'date_updated')
    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'middle_name', 'suffix', 'date_of_birth', 'gender', 'civil_status')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'email')
        }),
        ('Address', {
            'fields': ('house_number', 'street', 'barangay', 'city_municipality', 'province', 'region')
        }),
        ('Program Information', {
            'fields': ('beneficiary_id', 'status', 'dole_qualified', 'tesda_qualified')
        }),
        ('Freeze Information', {
            'fields': ('frozen_by', 'frozen_at', 'freeze_reason'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_by', 'updated_by', 'date_registered', 'date_updated')
        }),
    )


@admin.register(HouseholdMember)
class HouseholdMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'beneficiary', 'relationship', 'date_of_birth', 'gender', 'dole_qualified', 'tesda_qualified')
    list_filter = ('relationship', 'gender', 'dole_qualified', 'tesda_qualified')
    search_fields = ('first_name', 'last_name', 'beneficiary__beneficiary_id', 'beneficiary__first_name', 'beneficiary__last_name')
    readonly_fields = ('created_at', 'updated_at')
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Name'
