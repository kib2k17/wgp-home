from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from beneficiaries.models import Beneficiary

User = get_user_model()


class AttendanceStatus(models.TextChoices):
    PRESENT = 'PRESENT', 'Present'
    ABSENT = 'ABSENT', 'Absent'
    EXEMPTED = 'EXEMPTED', 'Exempted'


class AbsenceReason(models.TextChoices):
    SICK = 'SICK', 'Sick'
    EMERGENCY = 'EMERGENCY', 'Emergency'
    WORK = 'WORK', 'Work'
    FAMILY_MATTER = 'FAMILY_MATTER', 'Family Matter'
    OTHER = 'OTHER', 'Other'
    NO_REASON = 'NO_REASON', 'No Reason Provided'


class ComplianceRecord(models.Model):
    """Attendance/Compliance Record Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='compliance_records')
    activity_date = models.DateField()
    activity_type = models.CharField(max_length=100, help_text="Type of activity or program")
    
    # Attendance Status
    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT
    )
    
    # Absence Information
    is_absent = models.BooleanField(default=False)
    absence_reason = models.CharField(
        max_length=30,
        choices=AbsenceReason.choices,
        blank=True,
        null=True
    )
    absence_details = models.TextField(blank=True, null=True, help_text="Additional details about absence")
    
    # Recording Information
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='compliance_records')
    recorded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Approval/Validation
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='approved_compliance_records'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True, null=True)
    
    # Corrections
    is_corrected = models.BooleanField(default=False)
    corrected_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='corrected_compliance_records'
    )
    corrected_at = models.DateTimeField(null=True, blank=True)
    correction_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Compliance Record"
        verbose_name_plural = "Compliance Records"
        ordering = ['-activity_date', '-recorded_at']
        unique_together = [['beneficiary', 'activity_date', 'activity_type']]
        indexes = [
            models.Index(fields=['activity_date']),
            models.Index(fields=['status']),
            models.Index(fields=['is_approved']),
        ]
    
    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.activity_date} ({self.get_status_display()})"


class ComplianceReport(models.Model):
    """Compliance Report Summary Model"""
    report_date = models.DateField()
    report_period_start = models.DateField()
    report_period_end = models.DateField()
    
    # Statistics
    total_beneficiaries = models.IntegerField(default=0)
    present_count = models.IntegerField(default=0)
    absent_count = models.IntegerField(default=0)
    exempted_count = models.IntegerField(default=0)
    non_attendees_count = models.IntegerField(default=0)
    
    # Generated Information
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Compliance Report"
        verbose_name_plural = "Compliance Reports"
        ordering = ['-report_date']
    
    def __str__(self):
        return f"Compliance Report - {self.report_date}"
