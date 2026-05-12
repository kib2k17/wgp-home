from django.urls import path
from . import views

app_name = "grievances"

urlpatterns = [
    path("", views.grievances_dashboard, name="dashboard"),
    path("add/", views.add_grievance, name="add_grievance"),
    path("<int:grievance_id>/", views.view_grievance, name="view_grievance"),
    path("<int:grievance_id>/update/", views.update_grievance, name="update_grievance"),
    path("<int:grievance_id>/delete/", views.delete_grievance, name="delete_grievance"),
]







