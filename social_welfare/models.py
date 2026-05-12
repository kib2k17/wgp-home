from django.db import models
from django.contrib.auth import get_user_model
from beneficiaries.models import Beneficiary

User = get_user_model()


class VisitType(models.TextChoices):
    INITIAL = 'INITIAL', 'Initial Visit'
    FOLLOW_UP = 'FOLLOW_UP', 'Follow-up Visit'
    MONITORING = 'MONITORING', 'Monitoring Visit'
    CASE_CONFERENCE = 'CASE_CONFERENCE', 'Case Conference'
    OTHER = 'OTHER', 'Other'


class ExemptionStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending Validation'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'


class HouseholdVisit(models.Model):
    """Social Welfare Household Visit Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='household_visits')
    
    # Visit Information
    visit_date = models.DateField()
    visit_type = models.CharField(
        max_length=20,
        choices=VisitType.choices,
        default=VisitType.FOLLOW_UP
    )
    
    # Case Notes
    case_notes = models.TextField(help_text="Documentation of the visit and observations")
    observations = models.TextField(blank=True, null=True, help_text="Key observations during the visit")
    
    # Referrals
    referrals_made = models.TextField(blank=True, null=True, help_text="Referrals made during the visit")
    referral_agencies = models.CharField(max_length=500, blank=True, null=True, help_text="Agencies referred to")
    
    # Follow-up Required
    follow_up_required = models.BooleanField(default=False)
    follow_up_date = models.DateField(null=True, blank=True)
    follow_up_notes = models.TextField(blank=True, null=True)
    
    # Recording Information
    visited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='household_visits')
    recorded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Household Visit"
        verbose_name_plural = "Household Visits"
        ordering = ['-visit_date', '-recorded_at']
        indexes = [
            models.Index(fields=['visit_date']),
            models.Index(fields=['visit_type']),
            models.Index(fields=['follow_up_required']),
        ]
    
    def __str__(self):
        return f"Visit - {self.beneficiary.full_name} ({self.visit_date})"


class CaseManagementPlan(models.Model):
    """Case Management Plan Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='case_management_plans')
    
    # Plan Information
    plan_title = models.CharField(max_length=200)
    objectives = models.TextField(help_text="Objectives of the case management plan")
    interventions = models.TextField(help_text="Interventions to be implemented")
    target_outcomes = models.TextField(help_text="Expected outcomes")
    
    # Timeline
    start_date = models.DateField()
    target_completion_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_completed = models.BooleanField(default=False)
    
    # Outcomes
    outcomes_achieved = models.TextField(blank=True, null=True, help_text="Actual outcomes achieved")
    evaluation_notes = models.TextField(blank=True, null=True)
    
    # Recording Information
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='case_plans_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Case Management Plan"
        verbose_name_plural = "Case Management Plans"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['start_date']),
        ]
    
    def __str__(self):
        return f"Case Plan - {self.beneficiary.full_name} ({self.plan_title})"


class ExemptionRequest(models.Model):
    """Exemption Request Validation Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='exemption_requests')
    
    # Request Information
    request_reason = models.TextField(help_text="Reason for exemption request")
    supporting_documents = models.TextField(blank=True, null=True, help_text="Supporting documents provided (deprecated - use file fields)")
    
    # File Uploads
    medical_certificate = models.FileField(
        upload_to='exemptions/medical_certificates/%Y/%m/',
        blank=True,
        null=True,
        help_text="Medical Certificate document"
    )
    endorse_letter = models.FileField(
        upload_to='exemptions/endorse_letters/%Y/%m/',
        blank=True,
        null=True,
        help_text="Endorsement Letter document"
    )
    approval_letter = models.FileField(
        upload_to='exemptions/approval_letters/%Y/%m/',
        blank=True,
        null=True,
        help_text="Approval Letter document"
    )
    
    # Validation
    status = models.CharField(
        max_length=20,
        choices=ExemptionStatus.choices,
        default=ExemptionStatus.PENDING
    )
    validation_notes = models.TextField(blank=True, null=True, help_text="Notes from validation process")
    validation_outcome = models.TextField(blank=True, null=True, help_text="Outcome of the validation")
    
    # Document-specific comments
    medical_certificate_comment = models.TextField(blank=True, null=True, help_text="Comments/feedback on medical certificate")
    endorse_letter_comment = models.TextField(blank=True, null=True, help_text="Comments/feedback on endorsement letter")
    approval_letter_comment = models.TextField(blank=True, null=True, help_text="Comments/feedback on approval letter")
    
    # Recording Information
    requested_at = models.DateTimeField(auto_now_add=True)
    validated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='exemption_requests_validated'
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Exemption Request"
        verbose_name_plural = "Exemption Requests"
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['requested_at']),
        ]
    
    def __str__(self):
        return f"Exemption Request - {self.beneficiary.full_name} ({self.get_status_display()})"
