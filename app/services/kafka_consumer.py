from __future__ import annotations

import asyncio
import json
import logging
from contextlib import suppress
from typing import Any

from aiokafka import AIOKafkaConsumer

from app.config import settings
from app.database.database import async_session
from app.services.firebase import send_push_to_tokens
from app.services.subscriptions import get_enabled_subscriptions

logger = logging.getLogger(__name__)


class KafkaConsumerService:
    def __init__(self) -> None:
        self._consumer = AIOKafkaConsumer(
            settings.kafka.KAFKA_TOPIC_NEWS_CREATED,
            bootstrap_servers=settings.kafka.KAFKA_BOOTSTRAP_SERVERS,
            group_id=settings.kafka.KAFKA_GROUP_ID,
            auto_offset_reset="latest",
            enable_auto_commit=True,
            value_deserializer=lambda value: json.loads(value.decode("utf-8")),
        )
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        if self._running:
            return

        await self._consumer.start()
        self._running = True
        self._task = asyncio.create_task(self._consume_loop())

    async def stop(self) -> None:
        if not self._running:
            return

        if self._task:
            self._task.cancel()
            with suppress(asyncio.CancelledError):
                await self._task

        await self._consumer.stop()
        self._running = False

    async def _consume_loop(self) -> None:
        try:
            async for message in self._consumer:
                logger.info("Received message: %s", message)
                await self._handle_message(message.value)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Kafka consumer loop crashed")

    async def _handle_message(self, payload: dict[str, Any]) -> None:
        try:
            if payload.get("event") != "news.created":
                return

            async with async_session() as db:
                subscriptions = await get_enabled_subscriptions(db)

            tokens = [subscription.fcm_token for subscription in subscriptions]
            logger.info(f"tokens: {tokens}")
            if not tokens:
                return

            title = str(payload.get("title") or "Новая новость")
            content = str(payload.get("content") or "")
            body = content[:160] if content else "Появилась новая новость."

            await send_push_to_tokens(
                tokens,
                title=title,
                body=body,
                data={
                    "event": "news.created",
                    "news_title": title,
                    "news_body": body,
                    "news_id": payload.get("news_id", ""),
                    "author_id": payload.get("author_id", ""),
                },
            )
            logger.info(f"message: {payload} pushed to firebase")
        except Exception as e:
            logger.exception(f"Kafka consumer loop crashed: {e}")


kafka_consumer = KafkaConsumerService()