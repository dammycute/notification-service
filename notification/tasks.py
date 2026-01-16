# notifications/tasks.py

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import logging
import time

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_task(self, notification_id):
    """
    Main Celery task that processes notifications
    
    Args:
        notification_id: ID of the notification to process
    
    The 'bind=True' parameter gives us access to 'self' (the task instance)
    so we can call self.retry() for retry logic
    """
    from .models import Notification, NotificationLog
    
    try:
        # Get the notification from database
        notification = Notification.objects.get(id=notification_id)
        
        # Mark as processing
        notification.mark_as_processing()
        
        # Create log entry
        NotificationLog.objects.create(
            notification=notification,
            attempt_number=notification.retry_count + 1,
            status='processing',
            details='Starting notification delivery'
        )
        
        # Route to appropriate handler
        if notification.channel == Notification.CHANNEL_EMAIL:
            success = send_email_notification(notification)
        elif notification.channel == Notification.CHANNEL_WEBSOCKET:
            success = send_websocket_notification(notification)
        else:
            raise ValueError(f"Unknown channel: {notification.channel}")
        
        if success:
            # Mark as sent
            notification.mark_as_sent()
            
            # Log success
            NotificationLog.objects.create(
                notification=notification,
                attempt_number=notification.retry_count + 1,
                status='sent',
                details='Notification delivered successfully'
            )
            
            # Send real-time status update
            broadcast_notification_status(notification)
            
            logger.info(f"Notification {notification_id} sent successfully")
            return f"Notification {notification_id} sent successfully"
        else:
            raise Exception("Delivery failed")
            
    except Notification.DoesNotExist:
        logger.error(f"Notification {notification_id} not found")
        return f"Notification {notification_id} not found"
    
    except Exception as exc:
        # Handle failure
        notification = Notification.objects.get(id=notification_id)
        notification.increment_retry()
        
        error_msg = str(exc)
        logger.error(f"Error sending notification {notification_id}: {error_msg}")
        
        # Log the failure
        NotificationLog.objects.create(
            notification=notification,
            attempt_number=notification.retry_count,
            status='failed',
            details=error_msg
        )
        
        # Check if we can retry
        if notification.can_retry():
            # Retry with exponential backoff
            retry_delay = 60 * (2 ** notification.retry_count)  # 60s, 120s, 240s
            logger.info(f"Retrying notification {notification_id} in {retry_delay}s")
            
            raise self.retry(exc=exc, countdown=retry_delay)
        else:
            # Max retries reached
            notification.mark_as_failed(error_msg)
            broadcast_notification_status(notification)
            logger.error(f"Notification {notification_id} failed after max retries")


def send_email_notification(notification):
    """
    Send email notification
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        send_mail(
            subject=notification.subject,
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.recipient],
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f"Email sending failed: {str(e)}")
        raise


def send_websocket_notification(notification):
    """
    Send WebSocket notification
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        channel_layer = get_channel_layer()
        
        # Sanitize recipient to create valid group name
        # Remove invalid characters and ensure it's valid
        sanitized_recipient = sanitize_group_name(notification.recipient)
        group_name = f"notifications_{sanitized_recipient}"
        
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                'type': 'notification_message',
                'notification': {
                    'id': notification.id,
                    'subject': notification.subject,
                    'message': notification.message,
                    'timestamp': notification.created_at.isoformat(),
                }
            }
        )
        
        # Simulate delivery time
        time.sleep(1)
        return True
        
    except Exception as e:
        logger.error(f"WebSocket sending failed: {str(e)}")
        raise


def sanitize_group_name(name):
    """
    Sanitize a string to be used as a valid Channels group name.
    
    Rules:
    - Only ASCII alphanumerics, hyphens, underscores, periods
    - Length < 100 characters
    
    Args:
        name: String to sanitize
        
    Returns:
        Valid group name string
    """
    import re
    import hashlib
    
    # Replace @ with _at_
    name = name.replace('@', '_at_')
    
    # Remove any characters that aren't alphanumeric, hyphen, underscore, or period
    sanitized = re.sub(r'[^a-zA-Z0-9\-_.]', '_', name)
    
    # Ensure length is under 100 characters
    if len(sanitized) > 90:
        # Use a hash for very long names
        hash_suffix = hashlib.md5(sanitized.encode()).hexdigest()[:8]
        sanitized = sanitized[:80] + '_' + hash_suffix
    
    return sanitized


def broadcast_notification_status(notification):
    """
    Broadcast notification status update via WebSocket
    Used for real-time status tracking
    """
    try:
        channel_layer = get_channel_layer()
        
        async_to_sync(channel_layer.group_send)(
            'notification_status',  # General status channel
            {
                'type': 'status_update',
                'notification': {
                    'id': notification.id,
                    'status': notification.status,
                    'retry_count': notification.retry_count,
                    'updated_at': notification.updated_at.isoformat(),
                    'error_message': notification.error_message,
                }
            }
        )
    except Exception as e:
        logger.error(f"Failed to broadcast status: {str(e)}")