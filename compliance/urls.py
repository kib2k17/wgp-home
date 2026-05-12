from django.urls import path
from . import views

app_name = 'compliance'

urlpatterns = [
    path('', views.compliance_dashboard, name='dashboard'),
    path('encode/', views.encode_attendance, name='encode_attendance'),
    path('tag-absent/', views.tag_absent, name='tag_absent'),
    path('tag-absent/<int:record_id>/', views.tag_absent, name='tag_absent_edit'),
    path('records/', views.list_records, name='list_records'),
    path('compliance-list/', views.compliance_list, name='compliance_list'),
    path('update-status/', views.update_beneficiary_status, name='update_status'),
    path('generate-report/', views.generate_report, name='generate_report'),
]

