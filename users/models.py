from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import RegexValidator, MinLengthValidator, MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('account_status', 'active')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model for the stock trading application
    """
    USER_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('closed', 'Closed'),
    ]

    VERIFICATION_STATUS_CHOICES = [
        ('unverified', 'Unverified'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    # Primary key
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Authentication fields
    email = models.EmailField(unique=True, max_length=255)
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+254712345678'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, blank=True)
    
    # Personal information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    
    # Kenyan specific identification
    id_number = models.CharField(
        max_length=20, 
        blank=True, 
        validators=[MinLengthValidator(7)],
        help_text="Kenyan National ID number"
    )
    
    # Profile image
    profile_image = models.ImageField(
        upload_to='profile_images/',
        null=True,
        blank=True,
        help_text="User profile picture"
    )
    
    # Account status
    account_status = models.CharField(
        max_length=20,
        choices=USER_STATUS_CHOICES,
        default='pending'
    )
    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS_CHOICES,
        default='unverified'
    )
    
    # Financial information
    account_balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)]
    )
    virtual_balance = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=100000.00,  # Starting virtual balance for paper trading
        validators=[MinValueValidator(0)]
    )
    
    # Django auth fields
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # Preferences
    timezone = models.CharField(max_length=50, default='Africa/Nairobi')
    preferred_language = models.CharField(max_length=10, default='en')
    
    # Trading preferences
    risk_tolerance = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
        ],
        default='medium'
    )
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    price_alerts = models.BooleanField(default=True)
    
    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['account_status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.email} - {self.get_full_name()}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_short_name(self):
        return self.first_name

    @property
    def is_verified(self):
        return self.verification_status == 'verified'

    @property
    def can_trade(self):
        return self.account_status == 'active' and self.is_verified

    @property
    def total_portfolio_value(self):
        """Calculate total portfolio value across all portfolios"""
        from django.db.models import Sum
        total = self.portfolios.aggregate(
            total_value=Sum('holdings__current_value')
        )['total_value'] or 0
        return total

    def update_balance(self, amount, transaction_type):
        """
        Update user balance safely
        transaction_type: 'deposit' or 'withdraw'
        """
        if transaction_type == 'deposit':
            self.account_balance += amount
        elif transaction_type == 'withdraw':
            if self.account_balance >= amount:
                self.account_balance -= amount
            else:
                raise ValueError("Insufficient funds")
        self.save(update_fields=['account_balance'])


class UserAddress(models.Model):
    """
    User address information for KYC compliance
    """
    ADDRESS_TYPE_CHOICES = [
        ('residential', 'Residential'),
        ('postal', 'Postal'),
        ('work', 'Work'),
    ]

    KENYAN_COUNTIES = [
        ('nairobi', 'Nairobi'),
        ('mombasa', 'Mombasa'),
        ('kisumu', 'Kisumu'),
        ('nakuru', 'Nakuru'),
        ('kiambu', 'Kiambu'),
        ('kakamega', 'Kakamega'),
        ('baringo', 'Baringo'),
        ('bungoma', 'Bungoma'),
        ('busia', 'Busia'),
        ('elgeyo_marakwet', 'Elgeyo-Marakwet'),
        ('embu', 'Embu'),
        ('garissa', 'Garissa'),
        ('homa_bay', 'Homa Bay'),
        ('isiolo', 'Isiolo'),
        ('kajiado', 'Kajiado'),
        ('kericho', 'Kericho'),
        ('kirinyaga', 'Kirinyaga'),
        ('kisii', 'Kisii'),
        ('kitui', 'Kitui'),
        ('kwale', 'Kwale'),
        ('laikipia', 'Laikipia'),
        ('lamu', 'Lamu'),
        ('machakos', 'Machakos'),
        ('makueni', 'Makueni'),
        ('mandera', 'Mandera'),
        ('marsabit', 'Marsabit'),
        ('meru', 'Meru'),
        ('migori', 'Migori'),
        ('muranga', 'Murang\'a'),
        ('nandi', 'Nandi'),
        ('narok', 'Narok'),
        ('nyamira', 'Nyamira'),
        ('nyandarua', 'Nyandarua'),
        ('nyeri', 'Nyeri'),
        ('samburu', 'Samburu'),
        ('siaya', 'Siaya'),
        ('taita_taveta', 'Taita-Taveta'),
        ('tana_river', 'Tana River'),
        ('tharaka_nithi', 'Tharaka-Nithi'),
        ('trans_nzoia', 'Trans Nzoia'),
        ('turkana', 'Turkana'),
        ('uasin_gishu', 'Uasin Gishu'),
        ('vihiga', 'Vihiga'),
        ('wajir', 'Wajir'),
        ('west_pokot', 'West Pokot'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='addresses'
    )
    address_type = models.CharField(
        max_length=20,
        choices=ADDRESS_TYPE_CHOICES,
        default='residential'
    )
    street_address = models.TextField()
    city = models.CharField(max_length=100)
    county = models.CharField(max_length=50, choices=KENYAN_COUNTIES)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='Kenya')
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_addresses'
        verbose_name = 'User Address'
        verbose_name_plural = 'User Addresses'
        unique_together = ['user', 'address_type']

    def __str__(self):
        return f"{self.user.email} - {self.address_type}"

    def save(self, *args, **kwargs):
        # Ensure only one primary address per user
        if self.is_primary:
            UserAddress.objects.filter(
                user=self.user, 
                is_primary=True
            ).update(is_primary=False)
        super().save(*args, **kwargs)


class UserSession(models.Model):
    """
    Track user sessions for security and analytics
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='sessions'
    )
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'user_sessions'
        verbose_name = 'User Session'
        verbose_name_plural = 'User Sessions'
        indexes = [
            models.Index(fields=['user', 'login_time']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.login_time}"

    def get_session_duration(self):
        if self.logout_time:
            return self.logout_time - self.login_time
        return timezone.now() - self.login_time


class KYCVerification(models.Model):
    """
    KYC verification records for regulatory compliance
    """
    VERIFICATION_TYPE_CHOICES = [
        ('id_card', 'National ID'),
        ('passport', 'Passport'),
        ('driving_license', 'Driving License'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('needs_review', 'Needs Additional Review'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='kyc_verifications'
    )
    verification_type = models.CharField(
        max_length=20,
        choices=VERIFICATION_TYPE_CHOICES,
        default='id_card'
    )
    
    # Document details
    document_number = models.CharField(max_length=50)
    document_front = models.ImageField(upload_to='kyc_documents/')
    document_back = models.ImageField(
        upload_to='kyc_documents/', 
        null=True, 
        blank=True
    )
    
    # Verification status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    # Verification metadata
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='reviewed_kyc'
    )
    rejection_reason = models.TextField(blank=True)
    
    # Additional verification data
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=100, default='Kenyan')

    class Meta:
        db_table = 'kyc_verifications'
        verbose_name = 'KYC Verification'
        verbose_name_plural = 'KYC Verifications'
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['submitted_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.verification_type} - {self.status}"

    def approve(self, reviewed_by_user):
        self.status = 'approved'
        self.reviewed_at = timezone.now()
        self.reviewed_by = reviewed_by_user
        self.save()
        
        # Update user verification status
        self.user.verification_status = 'verified'
        self.user.save(update_fields=['verification_status'])

    def reject(self, reviewed_by_user, reason):
        self.status = 'rejected'
        self.reviewed_at = timezone.now()
        self.reviewed_by = reviewed_by_user
        self.rejection_reason = reason
        self.save()
        
        # Update user verification status
        self.user.verification_status = 'rejected'
        self.user.save(update_fields=['verification_status'])


class UserPreference(models.Model):
    """
    User preferences and settings
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='preferences'
    )
    
    # Trading preferences
    default_portfolio_type = models.CharField(
        max_length=10,
        choices=[('real', 'Real Money'), ('virtual', 'Paper Trading')],
        default='virtual'
    )
    
    # Display preferences
    chart_theme = models.CharField(
        max_length=20,
        choices=[('light', 'Light'), ('dark', 'Dark')],
        default='light'
    )
    default_timeframe = models.CharField(
        max_length=10,
        choices=[
            ('1d', '1 Day'),
            ('1w', '1 Week'),
            ('1m', '1 Month'),
            ('3m', '3 Months'),
            ('1y', '1 Year'),
        ],
        default='1m'
    )
    
    # Notification preferences
    email_marketing = models.BooleanField(default=True)
    market_updates = models.BooleanField(default=True)
    price_target_alerts = models.BooleanField(default=True)
    
    # Risk management preferences
    auto_stop_loss = models.BooleanField(default=False)
    stop_loss_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=10.00,
        validators=[MinValueValidator(0), MaxValueValidator(50)]
    )
    
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_preferences'
        verbose_name = 'User Preference'
        verbose_name_plural = 'User Preferences'

    def __str__(self):
        return f"Preferences for {self.user.email}"    
    
    # JWT-specific fields
    last_jwt_refresh = models.DateTimeField(null=True, blank=True)
    jwt_version = models.IntegerField(default=1, help_text="Increments on password change to invalidate all tokens")
    
    objects = CustomUserManager()

    def rotate_jwt_version(self):
        """Rotate JWT version to invalidate all existing tokens"""
        self.jwt_version += 1
        self.save(update_fields=['jwt_version', 'updated_at'])

    def update_last_jwt_refresh(self):
        """Update last JWT refresh timestamp"""
        self.last_jwt_refresh = timezone.now()
        self.save(update_fields=['last_jwt_refresh', 'updated_at'])

    def set_password(self, raw_password):
        """Override set_password to rotate JWT version on password change"""
        super().set_password(raw_password)
        self.rotate_jwt_version()
