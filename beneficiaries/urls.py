from django.urls import path
from . import views

app_name = 'beneficiaries'

urlpatterns = [
    path('', views.beneficiary_list, name='list'),
    path('<int:pk>/', views.beneficiary_detail, name='detail'),
]

