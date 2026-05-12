from django.urls import path
from . import views

app_name = 'community_engagement'

urlpatterns = [
    path('', views.cec_dashboard, name='dashboard'),
    path('tag-compliance/', views.tag_compliance, name='tag_compliance'),
    path('tag-compliance/<int:tag_id>/', views.tag_compliance, name='tag_compliance_edit'),
    path('compliance-list/', views.list_compliance, name='list_compliance'),
    path('update-status/', views.update_beneficiary_status_qualifications, name='update_status_qualifications'),
    path('add-household-member/', views.add_household_member, name='add_household_member'),
    path('add-household-member/<int:member_id>/', views.add_household_member, name='edit_household_member'),
    path('household-members/', views.list_household_members, name='list_household_members'),
]

