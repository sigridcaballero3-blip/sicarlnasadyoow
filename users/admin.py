from django.contrib import admin
from .models import UserProfile, FoodRequest, Notification

# Register your models here.
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_approved', 'user_email', 'user_date_joined')
    list_filter = ('role', 'is_approved')
    search_fields = ('user__username', 'user__email')
    list_editable = ('is_approved',)
    actions = ['approve_middlemen', 'reject_middlemen']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    def user_date_joined(self, obj):
        return obj.user.date_joined
    user_date_joined.short_description = 'Date Joined'
    
    def approve_middlemen(self, request, queryset):
        """Approve selected middlemen"""
        updated = queryset.filter(role='middleman', is_approved=False).update(is_approved=True)
        if updated:
            self.message_user(request, f'Successfully approved {updated} middleman account(s).')
        else:
            self.message_user(request, 'No unapproved middlemen were selected.')
    approve_middlemen.short_description = 'Approve selected middlemen'
    
    def reject_middlemen(self, request, queryset):
        """Reject selected middlemen by setting is_approved to False"""
        updated = queryset.filter(role='middleman', is_approved=False).update(is_approved=False)
        if updated:
            self.message_user(request, f'Successfully rejected {updated} middleman account(s).')
        else:
            self.message_user(request, 'No unapproved middlemen were selected.')
    reject_middlemen.short_description = 'Reject selected middlemen'


@admin.register(FoodRequest)
class FoodRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'middleman', 'donor', 'quantity', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'description', 'middleman__username', 'donor__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'notification_type', 'donor', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'donor__username', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
