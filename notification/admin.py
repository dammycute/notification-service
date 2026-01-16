# notifications/admin.py

from django.contrib import admin
from .models import Notification, NotificationLog


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """
    Admin interface for managing notifications
    """
    list_display = [
        'id', 'recipient', 'channel', 'subject', 
        'status', 'retry_count', 'created_at'
    ]
    list_filter = ['status', 'channel', 'created_at']
    search_fields = ['recipient', 'subject', 'message']
    readonly_fields = [
        'created_at', 'updated_at', 'sent_at', 
        'retry_count', 'error_message'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('recipient', 'channel', 'subject', 'message')
        }),
        ('Status', {
            'fields': ('status', 'retry_count', 'max_retries', 'error_message')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'sent_at')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing notification logs
    """
    list_display = [
        'id', 'notification', 'attempt_number', 
        'status', 'timestamp'
    ]
    list_filter = ['status', 'timestamp']
    search_fields = ['notification__subject', 'details']
    readonly_fields = ['notification', 'timestamp', 'attempt_number', 'status', 'details']
    
    def has_add_permission(self, request):
        # Don't allow manual creation of logs
        return False