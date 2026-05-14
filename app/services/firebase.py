from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import firebase_admin
from firebase_admin import credentials, messaging

from app.config import settings


def initialize_firebase() -> None:
    if firebase_admin._apps:
        return

    cred_path = Path(settings.firebase.FIREBASE_CREDENTIALS_PATH)
    cred = credentials.Certificate(str(cred_path))
    firebase_admin.initialize_app(cred)


async def send_push_to_token(
    token: str,
    *,
    title: str,
    body: str,
    data: dict[str, Any] | None = None,
) -> str:
    payload = {
        "notification_title": "Новая новость",
        "notification_body": str(title),
        **{k: str(v) for k, v in (data or {}).items()},
    }

    message = messaging.Message(
        token=token,
        data=payload,
    )

    return await asyncio.to_thread(messaging.send, message)


async def send_push_to_tokens(
    tokens: list[str],
    *,
    title: str,
    body: str,
    data: dict[str, Any] | None = None,
) -> list[str]:
    unique_tokens = list(dict.fromkeys(tokens))

    results: list[str] = []

    for token in unique_tokens:
        try:
            message_id = await send_push_to_token(
                token,
                title=title,
                body=body,
                data=data,
            )
            results.append(message_id)
        except Exception:
            continue

    return results