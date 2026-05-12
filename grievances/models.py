from django.db import models
from django.contrib.auth import get_user_model
from beneficiaries.models import Beneficiary

User = get_user_model()


class GrievanceStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    RESOLVED = 'RESOLVED', 'Resolved'
    CLOSED = 'CLOSED', 'Closed'
    REFERRED = 'REFERRED', 'Referred'


class GrievanceType(models.TextChoices):
    COMPLAINT = 'COMPLAINT', 'Complaint'
    QUERY = 'QUERY', 'Query'
    FEEDBACK = 'FEEDBACK', 'Feedback'
    RECOMMENDATION = 'RECOMMENDATION', 'Recommendation'
    OTHER = 'OTHER', 'Other'


class ReferralStatus(models.TextChoices):
    NOT_REFERRED = 'NOT_REFERRED', 'Not Referred'
    REFERRED = 'REFERRED', 'Referred'
    RESOLVED = 'RESOLVED', 'Resolved at Referral'


class Grievance(models.Model):
    """Grievance/Complaint/Query/Feedback Model"""
    beneficiary = models.ForeignKey(
        Beneficiary, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='grievances',
        help_text="Beneficiary (if applicable)"
    )
    
    # Grievance Information
    grievance_type = models.CharField(
        max_length=20,
        choices=GrievanceType.choices,
        default=GrievanceType.COMPLAINT
    )
    subject = models.CharField(max_length=200)
    description = models.TextField(help_text="Detailed description of the grievance")
    
    # Complainant Information (if not a beneficiary)
    complainant_name = models.CharField(max_length=200, blank=True, null=True)
    complainant_contact = models.CharField(max_length=100, blank=True, null=True)
    complainant_address = models.TextField(blank=True, null=True)
    
    # Status Tracking
    status = models.CharField(
        max_length=20,
        choices=GrievanceStatus.choices,
        default=GrievanceStatus.PENDING
    )
    
    # Action Taken
    action_taken = models.TextField(blank=True, null=True, help_text="Action taken to address the grievance")
    resolution_notes = models.TextField(blank=True, null=True, help_text="Resolution details")
    
    # Referral Information
    referral_status = models.CharField(
        max_length=20,
        choices=ReferralStatus.choices,
        default=ReferralStatus.NOT_REFERRED
    )
    referred_to = models.CharField(max_length=200, blank=True, null=True, help_text="Agency/Department referred to")
    referred_at = models.DateTimeField(null=True, blank=True)
    referral_notes = models.TextField(blank=True, null=True)
    
    # Recording Information
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='grievances_recorded')
    recorded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Resolution Information
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='grievances_resolved'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Grievance"
        verbose_name_plural = "Grievances"
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['grievance_type']),
            models.Index(fields=['referral_status']),
            models.Index(fields=['recorded_at']),
        ]
    
    def __str__(self):
        complainant = self.beneficiary.full_name if self.beneficiary else self.complainant_name or 'Anonymous'
        return f"{self.get_grievance_type_display()} - {complainant} ({self.get_status_display()})"


class GrievanceReport(models.Model):
    """Grievance Report Summary Model"""
    report_date = models.DateField()
    report_period_start = models.DateField()
    report_period_end = models.DateField()
    
    # Statistics by Type
    complaint_count = models.IntegerField(default=0)
    query_count = models.IntegerField(default=0)
    feedback_count = models.IntegerField(default=0)
    recommendation_count = models.IntegerField(default=0)
    other_count = models.IntegerField(default=0)
    
    # Statistics by Status
    pending_count = models.IntegerField(default=0)
    in_progress_count = models.IntegerField(default=0)
    resolved_count = models.IntegerField(default=0)
    closed_count = models.IntegerField(default=0)
    referred_count = models.IntegerField(default=0)
    
    total_grievances = models.IntegerField(default=0)
    
    # Generated Information
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Grievance Report"
        verbose_name_plural = "Grievance Reports"
        ordering = ['-report_date']
    
    def __str__(self):
        return f"Grievance Report - {self.report_date}"
