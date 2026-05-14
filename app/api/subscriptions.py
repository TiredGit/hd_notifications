from fastapi import APIRouter, Depends, HTTPException, status

from app.database.database import db_session
from app.schemas.subscriptions import (
    SubscriptionCreateRequest,
    SubscriptionResponse,
    SubscriptionTokenRequest,
)
from app.services.auth_check import get_current_user_id
from app.services.subscriptions import (
    create_or_update_subscription,
    disable_subscription,
    enable_subscription,
    list_user_subscriptions,
)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("/me", response_model=list[SubscriptionResponse])
async def get_my_subscriptions(
    db: db_session,
    user_id: int = Depends(get_current_user_id),
):
    return await list_user_subscriptions(db, user_id)


@router.post("/me", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_my_subscription(
    data: SubscriptionCreateRequest,
    db: db_session,
    user_id: int = Depends(get_current_user_id),
):
    return await create_or_update_subscription(db, user_id, data)


@router.patch("/me/enable", response_model=SubscriptionResponse)
async def enable_my_subscription(
    data: SubscriptionTokenRequest,
    db: db_session,
    user_id: int = Depends(get_current_user_id),
):
    try:
        return await enable_subscription(db, user_id, data.fcm_token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found")


@router.patch("/me/disable", response_model=SubscriptionResponse)
async def disable_my_subscription(
    data: SubscriptionTokenRequest,
    db: db_session,
    user_id: int = Depends(get_current_user_id),
):
    try:
        return await disable_subscription(db, user_id, data.fcm_token)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found")