from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, String, func, Integer, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class NotificationSubscription(Base):
    __tablename__ = "notification_subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    fcm_token: Mapped[str] = mapped_column(String(1024), nullable=False, unique=True, index=True)

    browser_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    device_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        onupdate=func.now(),
    )

    __table_args__ = (
        Index("ix_notification_subscriptions_user_enabled", "user_id", "is_enabled"),
    )