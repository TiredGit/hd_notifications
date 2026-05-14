from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SubscriptionCreateRequest(BaseModel):
    fcm_token: str = Field(..., min_length=20, max_length=1024)
    browser_name: str | None = Field(default=None, max_length=100)
    device_name: str | None = Field(default=None, max_length=100)
    is_enabled: bool = True


class SubscriptionTokenRequest(BaseModel):
    fcm_token: str = Field(..., min_length=20, max_length=1024)


class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    fcm_token: str
    browser_name: str | None = None
    device_name: str | None = None
    is_enabled: bool
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)