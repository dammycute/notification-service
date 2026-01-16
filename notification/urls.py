from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .api_views import NotificationViewSet

app_name = 'notifications'

router = DefaultRouter()
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    # Web views
    path('', views.dashboard, name='dashboard'),
    path('notification/<int:pk>/', views.notification_detail, name='detail'),
    path('websocket-test/', views.websocket_test, name='websocket_test'),
    
    # API endpoints (DRF)
    path('api/', include(router.urls)),
]