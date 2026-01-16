# notifications/consumers.py

import json
import re
import hashlib
from channels.generic.websocket import AsyncWebsocketConsumer


def sanitize_group_name(name):
    """
    Sanitize a string to be used as a valid Channels group name.
    Must match the function in tasks.py
    """
    # Replace @ with _at_
    name = name.replace('@', '_at_')
    
    # Remove any characters that aren't alphanumeric, hyphen, underscore, or period
    sanitized = re.sub(r'[^a-zA-Z0-9\-_.]', '_', name)
    
    # Ensure length is under 100 characters
    if len(sanitized) > 90:
        hash_suffix = hashlib.md5(sanitized.encode()).hexdigest()[:8]
        sanitized = sanitized[:80] + '_' + hash_suffix
    
    return sanitized


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for receiving real-time notifications
    
    This handles:
    1. Connection establishment
    2. Joining notification groups
    3. Receiving and broadcasting messages
    """
    
    async def connect(self):
        """
        Called when WebSocket connection is established
        """
        # Get user identifier from URL route (we'll pass this from frontend)
        self.user_id = self.scope['url_route']['kwargs'].get('user_id', 'anonymous')
        
        # Sanitize user_id to create valid group name
        sanitized_user_id = sanitize_group_name(self.user_id)
        self.user_group_name = f'notifications_{sanitized_user_id}'
        
        # Join user-specific notification group
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        # Also join the general status updates group
        await self.channel_layer.group_add(
            'notification_status',
            self.channel_name
        )
        
        # Accept the WebSocket connection
        await self.accept()
        
        # Send welcome message
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': f'Connected to notifications for user: {self.user_id}',
            'group': self.user_group_name
        }))
    
    async def disconnect(self, close_code):
        """
        Called when WebSocket connection is closed
        """
        # Leave notification groups
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )
        
        await self.channel_layer.group_discard(
            'notification_status',
            self.channel_name
        )
    
    async def receive(self, text_data):
        """
        Called when we receive a message from WebSocket
        (Not used in this implementation, but required for two-way communication)
        """
        pass
    
    async def notification_message(self, event):
        """
        Handler for notification messages
        Called when a notification is sent to the user's group
        """
        notification = event['notification']
        
        # Send notification to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': notification
        }))
    
    async def status_update(self, event):
        """
        Handler for status update messages
        Called when notification status changes
        """
        notification = event['notification']
        
        # Send status update to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'status_update',
            'notification': notification
        }))