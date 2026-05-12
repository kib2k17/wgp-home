from django import forms
from .models import Grievance, GrievanceStatus, GrievanceType, ReferralStatus


class GrievanceForm(forms.ModelForm):
    """Form for creating and updating grievances"""

    subject = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            }
        ),
        label="Subject",
        max_length=200,
    )

    description = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                "rows": 4,
            }
        ),
        label="Description",
    )

    action_taken = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                "rows": 3,
            }
        ),
        label="Action Taken",
    )

    resolution_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                "rows": 3,
            }
        ),
        label="Resolution Notes",
    )

    referral_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                "rows": 2,
            }
        ),
        label="Referral Notes",
    )

    class Meta:
        model = Grievance
        fields = [
            "beneficiary",
            "grievance_type",
            "subject",
            "description",
            "complainant_name",
            "complainant_contact",
            "complainant_address",
            "status",
            "action_taken",
            "resolution_notes",
            "referral_status",
            "referred_to",
            "referral_notes",
        ]
        widgets = {
            "grievance_type": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "referral_status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "beneficiary": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "complainant_name": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "complainant_contact": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "complainant_address": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                    "rows": 2,
                }
            ),
            "referred_to": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
        }


class GrievanceStatusForm(forms.ModelForm):
    """Form to update status, action taken, referral details"""

    class Meta:
        model = Grievance
        fields = [
            "status",
            "action_taken",
            "resolution_notes",
            "referral_status",
            "referred_to",
            "referral_notes",
        ]
        widgets = {
            "status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "referral_status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
            "action_taken": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                    "rows": 3,
                }
            ),
            "resolution_notes": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                    "rows": 3,
                }
            ),
            "referral_notes": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500",
                    "rows": 2,
                }
            ),
            "referred_to": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                }
            ),
        }







