from django.urls import path
from . import views

app_name = "retail"

urlpatterns = [
    path("", views.retail_dashboard, name="dashboard"),
    path("retailers/", views.list_retailers, name="list_retailers"),
    path("retailers/add/", views.add_retailer, name="add_retailer"),
    path("retailers/<int:retailer_id>/", views.view_retailer, name="view_retailer"),
    path("retailers/<int:retailer_id>/edit/", views.edit_retailer, name="edit_retailer"),
    path("retailers/<int:retailer_id>/toggle/", views.toggle_retailer_status, name="toggle_retailer_status"),
    path("retailers/bulk-action/", views.bulk_action_retailers, name="bulk_action_retailers"),
    path("redemptions/", views.redemption_history, name="redemption_history"),
    path("redemptions/<int:record_id>/status/", views.update_redemption_status, name="update_redemption_status"),
    path("attendance-list/", views.generate_attendance_list, name="attendance_list"),
    path("settlement-report/", views.generate_settlement_report, name="generate_settlement_report"),
]

