import asyncio
import contextlib
import json
import logging

import aio_pika
from aio_pika.abc import AbstractIncomingMessage, AbstractQueue
from redis.asyncio.client import Redis

from config import settings
from crud import notification as notif_crud
from database.db import async_session
from schemas.notification import NotificationEvent
from utils.metrics import BUSINESS_ACTIONS
from utils.modules.redis import get_redis

logger: logging.Logger = logging.getLogger(__name__)


class RabbitMQClient:
    def __init__(self) -> None:
        self.connection: aio_pika.abc.AbstractRobustConnection | None = None
        self.channel: aio_pika.abc.AbstractChannel | None = None
        self.queue_name = "portal_notifications"
        self._consumer_task: asyncio.Task[None] | None = None

    async def connect(self) -> None:
        self.connection = await aio_pika.connect_robust(settings.RABBITMQ_URL)
        self.channel = await self.connection.channel()
        await self.channel.set_qos(prefetch_count=10)
        await self.channel.declare_queue(self.queue_name, durable=True)
        self._consumer_task = asyncio.create_task(self._consume())

    async def close(self) -> None:
        if self._consumer_task:
            self._consumer_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._consumer_task
        if self.channel and not self.channel.is_closed:
            await self.channel.close()
        if self.connection and not self.connection.is_closed:
            await self.connection.close()

    async def publish_notification(self, event: NotificationEvent) -> None:
        if not self.channel:
            return
        message = aio_pika.Message(
            body=event.model_dump_json().encode("utf-8"),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        await self.channel.default_exchange.publish(
            message, routing_key=self.queue_name
        )

    async def _consume(self) -> None:
        while True:
            try:
                if not self.channel or self.channel.is_closed:
                    if self.connection and not self.connection.is_closed:
                        self.channel = await self.connection.channel()
                        await self.channel.set_qos(prefetch_count=10)
                    else:
                        await asyncio.sleep(2)
                        continue
                queue: AbstractQueue = await self.channel.declare_queue(
                    self.queue_name, durable=True
                )
                async with queue.iterator() as queue_iter:
                    async for message in queue_iter:
                        await self._process_message(message)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.exception("RabbitMQ consumer error, retrying in 3s: %s", exc)
                await asyncio.sleep(3)

    async def _process_message(self, message: AbstractIncomingMessage) -> None:
        async with message.process(requeue=False):
            try:
                data = json.loads(message.body.decode("utf-8"))
                event = NotificationEvent(**data)
                async with async_session() as session:
                    if event.user_id is not None:
                        await notif_crud.create_notification(
                            session=session,
                            user_id=event.user_id,
                            title=event.title,
                            message=event.message,
                        )
                    else:
                        await notif_crud.broadcast_notification(
                            session=session,
                            title=event.title,
                            message=event.message,
                        )
                    await session.commit()

                redis: Redis = await get_redis()
                channel: str = (
                    f"notifications:{event.user_id}"
                    if event.user_id is not None
                    else "notifications:broadcast"
                )
                await redis.publish(channel, event.model_dump_json())

                BUSINESS_ACTIONS.labels(action="notification_delivered").inc()
            except Exception as exc:
                logger.exception(
                    "Failed to process notification message: %s", exc
                )


rabbitmq_client = RabbitMQClient()
