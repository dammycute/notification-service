from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Notification
from .serializers import NotificationSerializer
from .tasks import send_notification_task

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

    def perform_create(self, serializer):
        notification = serializer.save()
        # Trigger the celery task to process the notification
        send_notification_task.delay(notification.id)

    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        notification = self.get_object()
        if notification.status == Notification.STATUS_FAILED:
            notification.status = Notification.STATUS_PENDING
            notification.retry_count = 0
            notification.save()
            send_notification_task.delay(notification.id)
            return Response({'status': 'retry triggered'})
        return Response(
            {'error': 'Only failed notifications can be retried manually'},
            status=status.HTTP_400_BAD_REQUEST
        )
