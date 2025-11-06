from django.urls import path
from . import consumer

# Use integer path converter for room_id to match numeric room IDs like /ws/chat/20/
websocket_urlpatterns = [
    path('ws/chat/<int:room_id>/', consumer.ChatConsumer.as_asgi()),
]


