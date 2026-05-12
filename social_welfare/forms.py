from django import forms
from .models import HouseholdVisit, ExemptionRequest, CaseManagementPlan, VisitType, ExemptionStatus
from beneficiaries.models import Beneficiary, BeneficiaryStatus


class HouseholdVisitForm(forms.ModelForm):
    """Form for documenting household visits"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.filter(is_archived=False),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    class Meta:
        model = HouseholdVisit
        fields = [
            'beneficiary', 'visit_date', 'visit_type', 'case_notes', 'observations',
            'referrals_made', 'referral_agencies', 'follow_up_required', 'follow_up_date', 'follow_up_notes'
        ]
        widgets = {
            'visit_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'visit_type': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'case_notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 4,
                'placeholder': 'Document the visit and observations...'
            }),
            'observations': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3,
                'placeholder': 'Key observations during the visit...'
            }),
            'referrals_made': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3,
                'placeholder': 'Referrals made during the visit...'
            }),
            'referral_agencies': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'Agencies referred to...'
            }),
            'follow_up_required': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500'
            }),
            'follow_up_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'follow_up_notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 2,
                'placeholder': 'Follow-up notes...'
            }),
        }


class FreezeUnfreezeForm(forms.Form):
    """Form for freezing/unfreezing beneficiary accounts"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.filter(is_archived=False),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    action = forms.ChoiceField(
        choices=[('FREEZE', 'Freeze Account'), ('UNFREEZE', 'Unfreeze Account')],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Action"
    )
    
    reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
            'rows': 4,
            'placeholder': 'Reason for freezing/unfreezing...'
        }),
        required=True,
        label="Reason/Validation Notes"
    )


class ExemptionRequestForm(forms.ModelForm):
    """Form for exemption requests"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.filter(is_archived=False),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    class Meta:
        model = ExemptionRequest
        fields = ['beneficiary', 'request_reason', 'medical_certificate', 'endorse_letter', 'approval_letter']
        widgets = {
            'request_reason': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 4,
                'placeholder': 'Reason for exemption request...'
            }),
            'medical_certificate': forms.FileInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100',
                'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
            }),
            'endorse_letter': forms.FileInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100',
                'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
            }),
            'approval_letter': forms.FileInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100',
                'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'
            }),
        }


class ExemptionValidationForm(forms.ModelForm):
    """Form for validating exemption requests"""
    class Meta:
        model = ExemptionRequest
        fields = ['status', 'validation_notes', 'validation_outcome', 'medical_certificate_comment', 'endorse_letter_comment', 'approval_letter_comment']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'validation_notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3,
                'placeholder': 'General notes from validation process...'
            }),
            'validation_outcome': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3,
                'placeholder': 'Overall outcome of the validation...'
            }),
            'medical_certificate_comment': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 2,
                'placeholder': 'Add comments if document is wrong or incomplete...'
            }),
            'endorse_letter_comment': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 2,
                'placeholder': 'Add comments if document is wrong or incomplete...'
            }),
            'approval_letter_comment': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 2,
                'placeholder': 'Add comments if document is wrong or incomplete...'
            }),
        }


class CaseManagementPlanForm(forms.ModelForm):
    """Form for case management plans"""
    beneficiary = forms.ModelChoiceField(
        queryset=Beneficiary.objects.filter(is_archived=False),
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        }),
        required=True,
        label="Beneficiary"
    )
    
    class Meta:
        model = CaseManagementPlan
        fields = [
            'beneficiary', 'plan_title', 'objectives', 'interventions', 'target_outcomes',
            'start_date', 'target_completion_date'
        ]
        widgets = {
            'plan_title': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'objectives': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3
            }),
            'interventions': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 4
            }),
            'target_outcomes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3
            }),
            'start_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'target_completion_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
        }


class CasePlanUpdateForm(forms.ModelForm):
    """Form for updating case management plans"""
    class Meta:
        model = CaseManagementPlan
        fields = [
            'is_active', 'is_completed', 'completion_date', 'outcomes_achieved', 'evaluation_notes'
        ]
        widgets = {
            'is_active': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500'
            }),
            'is_completed': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500'
            }),
            'completion_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
            }),
            'outcomes_achieved': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 4
            }),
            'evaluation_notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'rows': 3
            }),
        }



