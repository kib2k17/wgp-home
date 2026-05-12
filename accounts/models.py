from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    SUPER_USER = 'SUPER_USER', 'Super User/Administrator'
    CVO = 'CVO', 'Compliance Verification Officer'
    RMO = 'RMO', 'Retail Management Officer'
    CRO = 'CRO', 'Complaint Resolution Officer'
    SWO = 'SWO', 'Social Welfare Officer'
    CEC = 'CEC', 'Community Engagement Coordinator'


class User(AbstractUser):
    """Custom User Model with Role-Based Access Control"""
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.CVO,
        help_text="User role determining access permissions"
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def save(self, *args, **kwargs):
        """Override save to automatically set is_staff and is_superuser for SUPER_USER role"""
        if self.role == UserRole.SUPER_USER:
            self.is_staff = True
            self.is_superuser = True
        super().save(*args, **kwargs)
    
    @property
    def is_super_user(self):
        return self.role == UserRole.SUPER_USER
    
    @property
    def is_cvo(self):
        return self.role == UserRole.CVO
    
    @property
    def is_rmo(self):
        return self.role == UserRole.RMO
    
    @property
    def is_cro(self):
        return self.role == UserRole.CRO
    
    @property
    def is_swo(self):
        return self.role == UserRole.SWO
    
    @property
    def is_cec(self):
        return self.role == UserRole.CEC
