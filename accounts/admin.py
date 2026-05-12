from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'employee_id', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('WGP-HOME Information', {
            'fields': ('role', 'phone_number', 'employee_id')
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('WGP-HOME Information', {
            'fields': ('role', 'phone_number', 'employee_id', 'email')
        }),
    )
    search_fields = ('username', 'email', 'employee_id', 'first_name', 'last_name')
