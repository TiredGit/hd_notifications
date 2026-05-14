from fastapi import APIRouter
from app.api.subscriptions import router as subscription_router


main_router = APIRouter()
main_router.include_router(subscription_router)