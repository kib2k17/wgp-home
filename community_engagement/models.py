from django.db import models
from django.contrib.auth import get_user_model
from beneficiaries.models import Beneficiary

User = get_user_model()


class ComplianceTag(models.TextChoices):
    PRESENT = 'PRESENT', 'Present'
    ABSENT = 'ABSENT', 'Absent'


class ActivityType(models.TextChoices):
    COMMUNITY_MEETING = 'COMMUNITY_MEETING', 'Community Meeting'
    TRAINING = 'TRAINING', 'Training'
    WORKSHOP = 'WORKSHOP', 'Workshop'
    ORIENTATION = 'ORIENTATION', 'Orientation'
    ASSEMBLY = 'ASSEMBLY', 'Assembly'
    OTHER = 'OTHER', 'Other'


class BeneficiaryCompliance(models.Model):
    """Community Engagement Compliance Tagging Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='engagement_compliance')
    activity_date = models.DateField()
    activity_type = models.CharField(
        max_length=30,
        choices=ActivityType.choices,
        default=ActivityType.COMMUNITY_MEETING
    )
    activity_name = models.CharField(max_length=200, help_text="Name of the activity")
    
    # Compliance Tagging
    compliance_tag = models.CharField(
        max_length=20,
        choices=ComplianceTag.choices,
        default=ComplianceTag.PRESENT
    )
    
    # Recording Information
    tagged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='compliance_tags')
    tagged_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Notes
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Beneficiary Compliance (Community Engagement)"
        verbose_name_plural = "Beneficiary Compliance (Community Engagement)"
        ordering = ['-activity_date', '-tagged_at']
        unique_together = [['beneficiary', 'activity_date', 'activity_name']]
        indexes = [
            models.Index(fields=['activity_date']),
            models.Index(fields=['compliance_tag']),
        ]
    
    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.activity_name} ({self.get_compliance_tag_display()})"


class BeneficiaryStatusUpdate(models.Model):
    """WGP Beneficiary Status Update Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='status_updates')
    
    # Status Information
    previous_status = models.CharField(max_length=20, blank=True, null=True)
    new_status = models.CharField(max_length=20)
    status_change_reason = models.TextField(help_text="Reason for status change")
    
    # Qualifications Update
    dole_qualified_before = models.BooleanField(default=False)
    dole_qualified_after = models.BooleanField(default=False)
    tesda_qualified_before = models.BooleanField(default=False)
    tesda_qualified_after = models.BooleanField(default=False)
    
    # Recording Information
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='beneficiary_status_updates')
    updated_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Beneficiary Status Update"
        verbose_name_plural = "Beneficiary Status Updates"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['updated_at']),
            models.Index(fields=['new_status']),
        ]
    
    def __str__(self):
        return f"Status Update - {self.beneficiary.full_name} ({self.previous_status} → {self.new_status})"
