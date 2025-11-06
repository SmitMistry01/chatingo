import json
import logging

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer

logger = logging.getLogger(__name__)


# ws://localhost:8000/ws/chat/123/ → room_id = 123
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Log the attempt to help debug routing/handshake issues
        logger.info('WebSocket connect attempt. scope: %s', self.scope)
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat{self.room_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            logger.info('Received WS data: %s', data)

            message = data.get('message')
            username = data.get('username')
            room_id = data.get('room_id')

            if not (message and username and room_id):
                logger.warning('Incomplete message payload: %s', data)
                return

            # these are user defined
            user = await self.get_user(username)
            room = await self.get_room(room_id)

            saved = await self.save_message(room, user, message)
            logger.info('Message saved (id=%s) for room=%s by user=%s', getattr(saved, 'id', None), room_id, username)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'username': username,
                }
            )
        except Exception as exc:
            logger.exception('Error handling incoming websocket message: %s', exc)

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'username': event['username'],
        }))

    @staticmethod
    @database_sync_to_async
    def save_message(room, user, message):
        #lazy import
        from .models import Message
        msg = Message.objects.create(chatroom=room, sender=user, content=message)
        # Log created message id for easier debugging (will appear in server logs)
        logger.info('Saved message id=%s room=%s user=%s', msg.id, room.id)
        return msg

    @staticmethod
    @database_sync_to_async
    def get_room(room_id):
        from .models import ChatRoom
        return ChatRoom.objects.get(id=room_id)

    @staticmethod
    @database_sync_to_async
    def get_user(username):
        from django.contrib.auth.models import User
        return User.objects.get(username=username)
