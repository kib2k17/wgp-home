from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from decimal import Decimal
from beneficiaries.models import Beneficiary

User = get_user_model()


class RedemptionStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'


class Retailer(models.Model):
    """Retailer Information Model"""
    retailer_name = models.CharField(max_length=200)
    owner_name = models.CharField(max_length=200)
    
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
    
    # Business Information
    business_permit_number = models.CharField(max_length=100, blank=True, null=True)
    tin_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        verbose_name = "Retailer"
        verbose_name_plural = "Retailers"
        ordering = ['retailer_name']
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['barangay', 'city_municipality']),
        ]
    
    def __str__(self):
        return f"{self.retailer_name} - {self.barangay}"


class RedemptionRecord(models.Model):
    """Beneficiary Redemption Record Model"""
    beneficiary = models.ForeignKey(Beneficiary, on_delete=models.CASCADE, related_name='redemption_records')
    retailer = models.ForeignKey(Retailer, on_delete=models.CASCADE, related_name='redemption_records')
    
    # Redemption Information
    redemption_date = models.DateField()
    redemption_time = models.TimeField(auto_now_add=True)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    voucher_code = models.CharField(max_length=100, blank=True, null=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=RedemptionStatus.choices,
        default=RedemptionStatus.PENDING
    )
    
    # Recording Information
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='redemption_records')
    recorded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Notes
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Redemption Record"
        verbose_name_plural = "Redemption Records"
        ordering = ['-redemption_date', '-recorded_at']
        indexes = [
            models.Index(fields=['redemption_date']),
            models.Index(fields=['status']),
            models.Index(fields=['beneficiary', 'redemption_date']),
        ]
    
    def __str__(self):
        return f"{self.beneficiary.full_name} - {self.redemption_date} - ₱{self.amount}"


class SettlementReport(models.Model):
    """Retailer Settlement Report Model"""
    retailer = models.ForeignKey(Retailer, on_delete=models.CASCADE, related_name='settlement_reports')
    report_period_start = models.DateField()
    report_period_end = models.DateField()
    
    # Settlement Information
    total_redemptions = models.IntegerField(default=0)
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    settlement_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    
    # Status
    is_settled = models.BooleanField(default=False)
    settled_date = models.DateField(null=True, blank=True)
    
    # Generated Information
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Settlement Report"
        verbose_name_plural = "Settlement Reports"
        ordering = ['-report_period_end']
    
    def __str__(self):
        return f"Settlement - {self.retailer.retailer_name} ({self.report_period_start} to {self.report_period_end})"
