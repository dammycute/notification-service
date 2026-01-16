from rest_framework import serializers
from .models import Notification, NotificationLog

class NotificationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationLog
        fields = ['id', 'timestamp', 'attempt_number', 'status', 'details']

class NotificationSerializer(serializers.ModelSerializer):
    logs = NotificationLogSerializer(many=True, read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'channel', 'subject', 'message', 
            'status', 'retry_count', 'max_retries', 'created_at', 
            'updated_at', 'sent_at', 'error_message', 'metadata', 'logs'
        ]
        read_only_fields = [
            'status', 'retry_count', 'created_at', 'updated_at', 
            'sent_at', 'error_message'
        ]
