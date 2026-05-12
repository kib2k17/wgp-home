from django.urls import path
from . import views
from . import admin_views

# Use admin_views for admin routes
views.manage_users = admin_views.manage_users
views.manage_retailers = admin_views.manage_retailers
views.manage_beneficiaries = admin_views.manage_beneficiaries
views.generate_attendance_nes = admin_views.generate_attendance_nes
views.generate_statistics = admin_views.generate_statistics
views.archive_management = admin_views.archive_management
views.untagged_mistagged = admin_views.untagged_mistagged
views.approve_notifications = admin_views.approve_notifications
views.process_approval = admin_views.process_approval
views.tag_beneficiaries = admin_views.tag_beneficiaries
views.admin_dashboard = admin_views.admin_dashboard
views.add_user = admin_views.add_user
views.edit_user = admin_views.edit_user
views.edit_beneficiary = admin_views.edit_beneficiary

app_name = 'accounts'

urlpatterns = [
    path('', views.home_redirect, name='home'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('sync/', views.sync_data, name='sync'),
    
    # Super User Admin Routes (using 'administrator' prefix to avoid conflict with Django admin)
    path('administrator/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('administrator/users/', views.manage_users, name='manage_users'),
    path('administrator/users/add/', views.add_user, name='add_user'),
    path('administrator/users/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('administrator/retailers/', views.manage_retailers, name='manage_retailers'),
    path('administrator/beneficiaries/', views.manage_beneficiaries, name='manage_beneficiaries'),
    path('administrator/beneficiaries/<int:beneficiary_id>/edit/', views.edit_beneficiary, name='edit_beneficiary'),
    path('administrator/generate-attendance-nes/', views.generate_attendance_nes, name='generate_attendance_nes'),
    path('administrator/generate-statistics/', views.generate_statistics, name='generate_statistics'),
    path('administrator/archive/', views.archive_management, name='archive_management'),
    path('administrator/untagged-mistagged/', views.untagged_mistagged, name='untagged_mistagged'),
    path('administrator/approve-notifications/', views.approve_notifications, name='approve_notifications'),
    path('administrator/approve-notifications/<int:notification_id>/', views.process_approval, name='process_approval'),
    path('administrator/tag-beneficiaries/', views.tag_beneficiaries, name='tag_beneficiaries'),
]

