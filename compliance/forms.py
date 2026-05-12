from django import forms
from .models import ComplianceRecord, ComplianceReport, AttendanceStatus, AbsenceReason
from beneficiaries.models import Beneficiary, BeneficiaryStatus


class ComplianceRecordForm(forms.ModelForm):
    """Form for encoding attendance data"""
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
    
    activity_type = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'placeholder': 'e.g., Monthly Assembly, Training Session'
        }),
        required=True,
        label="Activity Type",
        max_length=100
    )
    
    status = forms.ChoiceField(
        choices=AttendanceStatus.choices,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'id': 'id_status'
        }),
        required=True,
        label="Attendance Status"
    )
    
    is_absent = forms.BooleanField(
        required=False,
        label="Mark as Absent",
        widget=forms.CheckboxInput(attrs={
            'class': 'h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded',
            'id': 'id_is_absent'
        })
    )
    
    absence_reason = forms.ChoiceField(
        choices=[('', '---------')] + list(AbsenceReason.choices),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'id': 'id_absence_reason'
        }),
        required=False,
        label="Absence Reason"
    )
    
    absence_details = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'Additional details about the absence...',
            'id': 'id_absence_details'
        }),
        required=False,
        label="Absence Details"
    )
    
    class Meta:
        model = ComplianceRecord
        fields = ['beneficiary', 'activity_date', 'activity_type', 'status', 'is_absent', 'absence_reason', 'absence_details']
    
    def clean(self):
        cleaned_data = super().clean()
        is_absent = cleaned_data.get('is_absent')
        status = cleaned_data.get('status')
        absence_reason = cleaned_data.get('absence_reason')
        
        # If marked as absent, ensure status is ABSENT
        if is_absent and status != AttendanceStatus.ABSENT:
            cleaned_data['status'] = AttendanceStatus.ABSENT
        
        # If status is ABSENT, ensure is_absent is True
        if status == AttendanceStatus.ABSENT:
            cleaned_data['is_absent'] = True
        
        # If absent, require absence reason
        if is_absent and not absence_reason:
            self.add_error('absence_reason', 'Please provide a reason for absence.')
        
        return cleaned_data


class BeneficiaryStatusUpdateForm(forms.Form):
    """Form for updating beneficiary status (freeze to active, etc.)"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.all(),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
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
    
    notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 3,
            'placeholder': 'Reason for status change...'
        }),
        required=False,
        label="Notes"
    )

