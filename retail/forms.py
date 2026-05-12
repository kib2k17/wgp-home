from django import forms
from .models import Retailer


class RetailerForm(forms.ModelForm):
    """Form for adding retailer information"""
    retailer_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Retailer Name",
        max_length=200
    )
    
    owner_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Owner Name",
        max_length=200
    )
    
    phone_number = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Phone Number",
        max_length=20
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Email"
    )
    
    barangay = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Barangay",
        max_length=100
    )
    
    city_municipality = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="City/Municipality",
        max_length=100
    )
    
    province = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Province",
        max_length=100
    )
    
    business_permit_number = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Business Permit Number",
        max_length=100
    )
    
    tin_number = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="TIN Number",
        max_length=50
    )
    
    house_number = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="House Number",
        max_length=50
    )
    
    street = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Street",
        max_length=200
    )
    
    region = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Region",
        max_length=100,
        initial='Caraga'
    )
    
    is_active = forms.BooleanField(
        widget=forms.CheckboxInput(attrs={
            'class': 'w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500'
        }),
        required=False,
        label="Active",
        initial=True
    )
    
    class Meta:
        model = Retailer
        fields = [
            'retailer_name', 'owner_name', 'phone_number', 'email',
            'house_number', 'street', 'barangay', 'city_municipality', 'province', 'region',
            'business_permit_number', 'tin_number', 'is_active'
        ]

