from django import forms
from .models import BeneficiaryCompliance, BeneficiaryStatusUpdate, ComplianceTag, ActivityType
from beneficiaries.models import Beneficiary, HouseholdMember, BeneficiaryStatus


class ComplianceTagForm(forms.ModelForm):
    """Form for tagging beneficiaries' compliance (absent/present)"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.all(),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    activity_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Activity Date"
    )
    
    activity_type = forms.ChoiceField(
        choices=ActivityType.choices,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Activity Type"
    )
    
    activity_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'e.g., Community Assembly, Skills Training'
        }),
        required=True,
        label="Activity Name",
        max_length=200
    )
    
    compliance_tag = forms.ChoiceField(
        choices=ComplianceTag.choices,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Compliance Tag"
    )
    
    notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'Additional notes...'
        }),
        required=False,
        label="Notes"
    )
    
    class Meta:
        model = BeneficiaryCompliance
        fields = ['beneficiary', 'activity_date', 'activity_type', 'activity_name', 'compliance_tag', 'notes']


class BeneficiaryStatusUpdateForm(forms.Form):
    """Form for updating beneficiary status and qualifications"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.all(),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'id': 'id_beneficiary'
        }),
        required=True,
        label="Beneficiary"
    )
    
    new_status = forms.ChoiceField(
        choices=BeneficiaryStatus.choices,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="New Status"
    )
    
    dole_qualified = forms.BooleanField(
        required=False,
        label="DOLE Qualified",
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        })
    )
    
    tesda_qualified = forms.BooleanField(
        required=False,
        label="TESDA Qualified",
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        })
    )
    
    status_change_reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'Reason for status change...'
        }),
        required=True,
        label="Status Change Reason"
    )
    
    notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 2,
            'placeholder': 'Additional notes...'
        }),
        required=False,
        label="Notes"
    )


class HouseholdMemberForm(forms.ModelForm):
    """Form for adding household members for skills profiling"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.all(),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="First Name",
        max_length=100
    )
    
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Last Name",
        max_length=100
    )
    
    middle_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=False,
        label="Middle Name",
        max_length=100
    )
    
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Date of Birth"
    )
    
    gender = forms.ChoiceField(
        choices=[
            ('MALE', 'Male'),
            ('FEMALE', 'Female'),
            ('OTHER', 'Other'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Gender"
    )
    
    relationship = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'e.g., Spouse, Child, Parent, Sibling'
        }),
        required=True,
        label="Relationship",
        max_length=50,
        help_text="Relationship to beneficiary"
    )
    
    skills = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'List skills and competencies...'
        }),
        required=False,
        label="Skills and Competencies"
    )
    
    education_level = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'e.g., Elementary, High School, College'
        }),
        required=False,
        label="Education Level",
        max_length=100
    )
    
    occupation = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'Current occupation or job'
        }),
        required=False,
        label="Occupation",
        max_length=100
    )
    
    dole_qualified = forms.BooleanField(
        required=False,
        label="DOLE Qualified",
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        })
    )
    
    tesda_qualified = forms.BooleanField(
        required=False,
        label="TESDA Qualified",
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
        })
    )
    
    class Meta:
        model = HouseholdMember
        fields = [
            'beneficiary', 'first_name', 'last_name', 'middle_name',
            'date_of_birth', 'gender', 'relationship',
            'skills', 'education_level', 'occupation',
            'dole_qualified', 'tesda_qualified'
        ]

