from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinLengthValidator

User = get_user_model()


class BeneficiaryStatus(models.TextChoices):
    ACTIVE = 'ACTIVE', 'Active'
    FROZEN = 'FROZEN', 'Frozen'
    INACTIVE = 'INACTIVE', 'Inactive'
    EXEMPTED = 'EXEMPTED', 'Exempted'
    ARCHIVED = 'ARCHIVED', 'Archived'


class BeneficiaryCategory(models.TextChoices):
    """Beneficiary Categories for Classification"""
    PWD = 'PWD', 'Person with Disability (PWD)'
    SENIOR_CITIZEN = 'SENIOR_CITIZEN', 'Senior Citizen'
    SOLO_PARENT = 'SOLO_PARENT', 'Solo Parent'
    FOUR_PS = '4PS', '4Ps (Pantawid Pamilyang Pilipino Program)'
    WELL_OFF = 'WELL_OFF', 'Well-off'
    DECEASED = 'DECEASED', 'Deceased'
    NONE = 'NONE', 'None'


class ArchiveReason(models.TextChoices):
    """Reasons for archiving beneficiaries"""
    UNTAGGED = 'UNTAGGED', 'Untagged Beneficiary'
    MISTAGGED = 'MISTAGGED', 'Mistagged Beneficiary'
    SWO_APPROVED = 'SWO_APPROVED', 'Approved by SWO'
    COMPLIANCE_APPROVED = 'COMPLIANCE_APPROVED', 'Approved by Compliance'
    TAGGED_CATEGORY = 'TAGGED_CATEGORY', 'Tagged (4Ps, Well-off, Deceased)'
    OTHER = 'OTHER', 'Other'


class Beneficiary(models.Model):
    """Beneficiary/Household Model"""
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    suffix = models.CharField(max_length=10, blank=True, null=True)
    
    # Personal Information
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ])
    civil_status = models.CharField(max_length=20, blank=True, null=True)
    
    # Contact Information
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    
    # Address
    house_number = models.CharField(max_length=50, blank=True, null=True)
    street = models.CharField(max_length=200, blank=True, null=True)
    barangay = models.CharField(max_length=100)
    city_municipality = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    region = models.CharField(max_length=100, default='Caraga')
    
    # Program Information
    beneficiary_id = models.CharField(
        max_length=50, 
        unique=True,
        validators=[MinLengthValidator(8)],
        help_text="Unique beneficiary identifier"
    )
    status = models.CharField(
        max_length=20,
        choices=BeneficiaryStatus.choices,
        default=BeneficiaryStatus.ACTIVE
    )
    
    # Skills and Qualifications
    dole_qualified = models.BooleanField(default=False, help_text="Qualified for DOLE programs")
    tesda_qualified = models.BooleanField(default=False, help_text="Qualified for TESDA programs")
    
    # Beneficiary Categories/Tags
    category = models.CharField(
        max_length=20,
        choices=BeneficiaryCategory.choices,
        default=BeneficiaryCategory.NONE,
        help_text="Primary category classification"
    )
    is_pwd = models.BooleanField(default=False, help_text="Person with Disability")
    is_senior_citizen = models.BooleanField(default=False, help_text="Senior Citizen (60 years and above)")
    is_solo_parent = models.BooleanField(default=False, help_text="Solo Parent")
    is_4ps = models.BooleanField(default=False, help_text="4Ps Beneficiary")
    is_well_off = models.BooleanField(default=False, help_text="Well-off (not eligible)")
    is_deceased = models.BooleanField(default=False, help_text="Deceased")
    
    # Archive Information
    is_archived = models.BooleanField(default=False, help_text="Archived beneficiary")
    archived_at = models.DateTimeField(null=True, blank=True)
    archived_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='beneficiaries_archived'
    )
    archive_reason = models.CharField(
        max_length=30,
        choices=ArchiveReason.choices,
        blank=True,
        null=True
    )
    archive_notes = models.TextField(blank=True, null=True)
    
    # Timestamps
    date_registered = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='beneficiaries_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='beneficiaries_updated')
    
    # Freeze information
    frozen_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='beneficiaries_frozen')
    frozen_at = models.DateTimeField(null=True, blank=True)
    freeze_reason = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Beneficiary"
        verbose_name_plural = "Beneficiaries"
        ordering = ['-date_registered']
        indexes = [
            models.Index(fields=['beneficiary_id']),
            models.Index(fields=['status']),
            models.Index(fields=['is_archived']),
            models.Index(fields=['category']),
            models.Index(fields=['barangay', 'city_municipality']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.beneficiary_id})"
    
    @property
    def full_name(self):
        name = f"{self.first_name} {self.last_name}"
        if self.middle_name:
            name = f"{self.first_name} {self.middle_name} {self.last_name}"
        if self.suffix:
            name += f" {self.suffix}"
        return name
    
    def calculate_age(self):
        """Calculate age from date of birth"""
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
    
    @property
    def age(self):
        """Age property"""
        return self.calculate_age()
    
    def track_change(self, change_type, field_name, old_value, new_value, description, changed_by):
        """Helper method to track changes"""
        BeneficiaryChangeHistory.objects.create(
            beneficiary=self,
            change_type=change_type,
            field_name=field_name,
            old_value=str(old_value) if old_value is not None else None,
            new_value=str(new_value) if new_value is not None else None,
            change_description=description,
            changed_by=changed_by
        )


class HouseholdMember(models.Model):
    """Household Member Model for Skills Profiling"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='household_members')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    
    # Personal Information
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ])
    relationship = models.CharField(max_length=50, help_text="Relationship to beneficiary (e.g., Spouse, Child, Parent)")
    
    # Skills Profile
    skills = models.TextField(blank=True, null=True, help_text="Skills and competencies")
    education_level = models.CharField(max_length=100, blank=True, null=True)
    occupation = models.CharField(max_length=100, blank=True, null=True)
    
    # Qualifications
    dole_qualified = models.BooleanField(default=False)
    tesda_qualified = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        verbose_name = "Household Member"
        verbose_name_plural = "Household Members"
        ordering = ['-created_at']
    
    @property
    def full_name(self):
        """Full name property"""
        name = f"{self.first_name} {self.last_name}"
        if self.middle_name:
            name = f"{self.first_name} {self.middle_name} {self.last_name}"
        return name
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.beneficiary.full_name}"


class ApprovalNotification(models.Model):
    """Model for tracking approval notifications from SWO and Compliance"""
    APPROVAL_TYPE_CHOICES = [
        ('SWO', 'SWO Notification'),
        ('COMPLIANCE', 'Compliance Notification'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    approval_type = models.CharField(max_length=20, choices=APPROVAL_TYPE_CHOICES)
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='approval_notifications')
    notification_details = models.TextField(help_text="Details of the notification")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    # Request Information
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='notifications_created')
    requested_at = models.DateTimeField(auto_now_add=True)
    
    # Approval Information
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications_approved'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Approval Notification"
        verbose_name_plural = "Approval Notifications"
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.get_approval_type_display()} - {self.beneficiary.full_name} ({self.get_status_display()})"


class BeneficiaryChangeHistory(models.Model):
    """Track all changes made to beneficiaries for audit trail"""
    CHANGE_TYPE_CHOICES = [
        ('STATUS', 'Status Change'),
        ('TAG', 'Tag/Category Change'),
        ('PERSONAL_INFO', 'Personal Information'),
        ('ADDRESS', 'Address'),
        ('QUALIFICATION', 'Qualification'),
        ('FREEZE', 'Freeze/Unfreeze'),
        ('ARCHIVE', 'Archive'),
        ('OTHER', 'Other'),
    ]
    
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='change_history')
    change_type = models.CharField(max_length=20, choices=CHANGE_TYPE_CHOICES)
    field_name = models.CharField(max_length=100, help_text="Name of the field that changed")
    old_value = models.TextField(blank=True, null=True, help_text="Previous value")
    new_value = models.TextField(blank=True, null=True, help_text="New value")
    change_description = models.TextField(help_text="Description of the change")
    
    # Who made the change
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='beneficiary_changes')
    changed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Beneficiary Change History"
        verbose_name_plural = "Beneficiary Change Histories"
        ordering = ['-changed_at']
        indexes = [
            models.Index(fields=['beneficiary', '-changed_at']),
            models.Index(fields=['change_type']),
        ]
    
    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.get_change_type_display()} ({self.changed_at})"