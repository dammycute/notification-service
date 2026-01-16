# notifications/views.py

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Notification, NotificationLog
from .tasks import send_notification_task
import json


def websocket_test(request):
    """
    WebSocket testing page
    """
    return render(request, 'notifications/websocket_test.html')


def dashboard(request):
    """
    Main dashboard view showing all notifications
    """
    notifications = Notification.objects.all()[:50]  # Latest 50
    
    # Count by status
    status_counts = {
        'pending': Notification.objects.filter(status=Notification.STATUS_PENDING).count(),
        'processing': Notification.objects.filter(status=Notification.STATUS_PROCESSING).count(),
        'sent': Notification.objects.filter(status=Notification.STATUS_SENT).count(),
        'failed': Notification.objects.filter(status=Notification.STATUS_FAILED).count(),
    }
    
    context = {
        'notifications': notifications,
        'status_counts': status_counts,
    }
    return render(request, 'notification/dashboard.html', context)


def notification_detail(request, pk):
    """
    Detailed view of a single notification with logs
    """
    notification = get_object_or_404(Notification, pk=pk)
    logs = notification.logs.all()
    
    context = {
        'notification': notification,
        'logs': logs,
    }
    return render(request, 'notification/detail.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def create_notification(request):
    """
    API endpoint to create a new notification
    
    POST /api/notifications/create/
    Body: {
        "recipient": "user@example.com",
        "channel": "email" or "websocket",
        "subject": "Your notification subject",
        "message": "Your notification message"
    }
    """
    try:
        data = json.loads(request.body)
        
        # Validate required fields
        required_fields = ['recipient', 'channel', 'subject', 'message']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }, status=400)
        
        # Validate channel
        valid_channels = [Notification.CHANNEL_EMAIL, Notification.CHANNEL_WEBSOCKET]
        if data['channel'] not in valid_channels:
            return JsonResponse({
                'success': False,
                'error': f'Invalid channel. Must be one of: {valid_channels}'
            }, status=400)
        
        # Create notification
        notification = Notification.objects.create(
            recipient=data['recipient'],
            channel=data['channel'],
            subject=data['subject'],
            message=data['message'],
            metadata=data.get('metadata', {})
        )
        
        # Queue the notification for processing
        send_notification_task.delay(notification.id)
        
        return JsonResponse({
            'success': True,
            'notification_id': notification.id,
            'message': 'Notification queued for delivery'
        }, status=201)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@require_http_methods(["GET"])
def notification_status(request, pk):
    """
    API endpoint to get notification status
    
    GET /api/notifications/{id}/status/
    """
    try:
        notification = Notification.objects.get(pk=pk)
        
        return JsonResponse({
            'success': True,
            'notification': {
                'id': notification.id,
                'status': notification.status,
                'channel': notification.channel,
                'recipient': notification.recipient,
                'subject': notification.subject,
                'retry_count': notification.retry_count,
                'max_retries': notification.max_retries,
                'created_at': notification.created_at.isoformat(),
                'updated_at': notification.updated_at.isoformat(),
                'sent_at': notification.sent_at.isoformat() if notification.sent_at else None,
                'error_message': notification.error_message,
            }
        })
        
    except Notification.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Notification not found'
        }, status=404)


@require_http_methods(["GET"])
def list_notifications(request):
    """
    API endpoint to list notifications with filters
    
    GET /api/notifications/list/?status=pending&channel=email
    """
    notifications = Notification.objects.all()
    
    # Apply filters
    status = request.GET.get('status')
    if status:
        notifications = notifications.filter(status=status)
    
    channel = request.GET.get('channel')
    if channel:
        notifications = notifications.filter(channel=channel)
    
    # Limit results
    limit = int(request.GET.get('limit', 50))
    notifications = notifications[:limit]
    
    # Serialize
    data = [{
        'id': n.id,
        'recipient': n.recipient,
        'channel': n.channel,
        'subject': n.subject,
        'status': n.status,
        'retry_count': n.retry_count,
        'created_at': n.created_at.isoformat(),
    } for n in notifications]
    
    return JsonResponse({
        'success': True,
        'count': len(data),
        'notifications': data
    })