from django.urls import path
from . import views

app_name = 'social_welfare'

urlpatterns = [
    path('', views.swo_dashboard, name='dashboard'),
    path('visits/', views.list_visits, name='list_visits'),
    path('visits/add/', views.document_visit, name='document_visit'),
    path('visits/<int:visit_id>/', views.view_visit, name='view_visit'),
    path('visits/<int:visit_id>/edit/', views.document_visit, name='edit_visit'),
    path('freeze-unfreeze/', views.freeze_unfreeze_account, name='freeze_unfreeze'),
    path('exemptions/', views.list_exemption_requests, name='list_exemptions'),
    path('exemptions/add/', views.add_exemption_request, name='add_exemption'),
    path('exemptions/<int:request_id>/', views.view_exemption, name='view_exemption'),
    path('exemptions/<int:request_id>/validate/', views.validate_exemption, name='validate_exemption'),
    path('case-plans/', views.list_case_plans, name='list_case_plans'),
    path('case-plans/add/', views.create_case_plan, name='create_case_plan'),
    path('case-plans/<int:plan_id>/', views.view_case_plan, name='view_case_plan'),
    path('case-plans/<int:plan_id>/edit/', views.create_case_plan, name='edit_case_plan'),
    path('case-plans/<int:plan_id>/update/', views.update_case_plan, name='update_case_plan'),
]



