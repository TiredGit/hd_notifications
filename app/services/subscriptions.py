from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import NotificationSubscription
from app.schemas.subscriptions import SubscriptionCreateRequest


async def list_user_subscriptions(
    db: AsyncSession,
    user_id: int,
) -> list[NotificationSubscription]:
    result = await db.execute(
        select(NotificationSubscription)
        .where(NotificationSubscription.user_id == user_id)
        .order_by(NotificationSubscription.created_at.desc())
    )
    return list(result.scalars().all())


async def get_subscription_by_token(
    db: AsyncSession,
    user_id: int,
    fcm_token: str,
) -> NotificationSubscription | None:
    result = await db.execute(
        select(NotificationSubscription).where(
            NotificationSubscription.user_id == user_id,
            NotificationSubscription.fcm_token == fcm_token,
        )
    )
    return result.scalar_one_or_none()


async def create_or_update_subscription(
    db: AsyncSession,
    user_id: int,
    data: SubscriptionCreateRequest,
) -> NotificationSubscription:
    result = await db.execute(
        select(NotificationSubscription).where(
            NotificationSubscription.fcm_token == data.fcm_token
        )
    )
    subscription = result.scalar_one_or_none()

    if subscription:
        subscription.user_id = user_id
        subscription.browser_name = data.browser_name
        subscription.device_name = data.device_name
        subscription.is_enabled = data.is_enabled
    else:
        subscription = NotificationSubscription(
            user_id=user_id,
            fcm_token=data.fcm_token,
            browser_name=data.browser_name,
            device_name=data.device_name,
            is_enabled=data.is_enabled,
        )
        db.add(subscription)

    await db.commit()
    await db.refresh(subscription)
    return subscription


async def enable_subscription(
    db: AsyncSession,
    user_id: int,
    fcm_token: str,
) -> NotificationSubscription:
    subscription = await get_subscription_by_token(db, user_id, fcm_token)
    if not subscription:
        subscription = await _get_subscription_or_fail(db, fcm_token, user_id)

    subscription.is_enabled = True
    await db.commit()
    await db.refresh(subscription)
    return subscription


async def disable_subscription(
    db: AsyncSession,
    user_id: int,
    fcm_token: str,
) -> NotificationSubscription:
    subscription = await get_subscription_by_token(db, user_id, fcm_token)
    if not subscription:
        subscription = await _get_subscription_or_fail(db, fcm_token, user_id)

    subscription.is_enabled = False
    await db.commit()
    await db.refresh(subscription)
    return subscription


async def get_enabled_subscriptions(
    db: AsyncSession,
) -> list[NotificationSubscription]:
    result = await db.execute(
        select(NotificationSubscription).where(
            NotificationSubscription.is_enabled.is_(True)
        )
    )
    return list(result.scalars().all())


async def _get_subscription_or_fail(
    db: AsyncSession,
    fcm_token: str,
    user_id: int,
) -> NotificationSubscription:
    result = await db.execute(
        select(NotificationSubscription).where(
            NotificationSubscription.fcm_token == fcm_token,
            NotificationSubscription.user_id == user_id,
        )
    )
    subscription = result.scalar_one_or_none()
    if not subscription:
        raise ValueError("Subscription not found")
    return subscription