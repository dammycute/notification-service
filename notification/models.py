# notifications/models.py

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Notification(models.Model):
    """
    Main notification model that tracks each notification's lifecycle
    """
    
    # Channel choices
    CHANNEL_EMAIL = 'email'
    CHANNEL_WEBSOCKET = 'websocket'
    CHANNEL_CHOICES = [
        (CHANNEL_EMAIL, 'Email'),
        (CHANNEL_WEBSOCKET, 'WebSocket'),
    ]
    
    # Status choices
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_SENT = 'sent'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SENT, 'Sent'),
        (STATUS_FAILED, 'Failed'),
    ]
    
    # Core fields
    recipient = models.EmailField(help_text="Recipient's email or user identifier")
    channel = models.CharField(
        max_length=20, 
        choices=CHANNEL_CHOICES,
        help_text="Delivery channel for this notification"
    )
    subject = models.CharField(max_length=255, help_text="Notification subject/title")
    message = models.TextField(help_text="Notification content")
    
    # Status tracking
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default=STATUS_PENDING
    )
    retry_count = models.IntegerField(
        default=0,
        help_text="Number of retry attempts made"
    )
    max_retries = models.IntegerField(
        default=3,
        help_text="Maximum number of retry attempts allowed"
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Error tracking
    error_message = models.TextField(
        blank=True, 
        null=True,
        help_text="Last error message if delivery failed"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict, 
        blank=True,
        help_text="Additional data for this notification"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['channel', 'status']),
        ]
    
    def __str__(self):
        return f"{self.channel.upper()}: {self.subject} - {self.status}"
    
    def mark_as_processing(self):
        """Mark notification as currently being processed"""
        self.status = self.STATUS_PROCESSING
        self.save(update_fields=['status', 'updated_at'])
    
    def mark_as_sent(self):
        """Mark notification as successfully sent"""
        self.status = self.STATUS_SENT
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at', 'updated_at'])
    
    def mark_as_failed(self, error_msg=None):
        """Mark notification as failed with optional error message"""
        self.status = self.STATUS_FAILED
        if error_msg:
            self.error_message = error_msg
        self.save(update_fields=['status', 'error_message', 'updated_at'])
    
    def increment_retry(self):
        """Increment retry counter"""
        self.retry_count += 1
        self.save(update_fields=['retry_count', 'updated_at'])
    
    def can_retry(self):
        """Check if notification can be retried"""
        return self.retry_count < self.max_retries


class NotificationLog(models.Model):
    """
    Detailed log of each notification attempt for debugging and auditing
    """
    notification = models.ForeignKey(
        Notification, 
        on_delete=models.CASCADE, 
        related_name='logs'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    attempt_number = models.IntegerField()
    status = models.CharField(max_length=20)
    details = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Log #{self.attempt_number} for {self.notification.id}"