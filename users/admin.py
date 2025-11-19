from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserAddress, UserSession, KYCVerification, UserPreference

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'account_status', 'verification_status', 'is_staff', 'created_at')
    list_filter = ('account_status', 'verification_status', 'is_staff', 'is_active', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'date_of_birth', 'phone_number', 'id_number', 'profile_image')}),
        ('Account Status', {'fields': ('account_status', 'verification_status')}),
        ('Financial Info', {'fields': ('account_balance', 'virtual_balance', 'risk_tolerance')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Preferences', {'fields': ('timezone', 'preferred_language', 'email_notifications', 'sms_notifications')}),
        ('Important Dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )

@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'address_type', 'city', 'county', 'is_primary')
    list_filter = ('county', 'address_type', 'is_primary')
    search_fields = ('user__email', 'city', 'street_address')

@admin.register(KYCVerification)
class KYCVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'verification_type', 'status', 'submitted_at', 'reviewed_at')
    list_filter = ('status', 'verification_type', 'submitted_at')
    search_fields = ('user__email', 'document_number')
    readonly_fields = ('submitted_at',)
    actions = ['approve_verifications', 'reject_verifications']

    def approve_verifications(self, request, queryset):
        for verification in queryset:
            verification.approve(request.user)
        self.message_user(request, f"{queryset.count()} KYC verifications approved.")
    approve_verifications.short_description = "Approve selected KYC verifications"

    def reject_verifications(self, request, queryset):
        for verification in queryset:
            verification.reject(request.user, "Rejected via admin action")
        self.message_user(request, f"{queryset.count()} KYC verifications rejected.")
    reject_verifications.short_description = "Reject selected KYC verifications"

admin.site.register(UserSession)
admin.site.register(UserPreference)


