"""Модели заказа и остатков Petstore.

Контракт взят из Swagger-спецификации: `#/definitions/Order` для заказа и
`#/definitions/...` для ответа `GET /store/inventory` (карта
«статус → количество»).
"""

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, RootModel

from utils.fakers import random_number


class OrderStatus(str, Enum):
    """Статусы заказа из спецификации."""

    placed = "placed"
    approved = "approved"
    delivered = "delivered"


class OrderFields(BaseModel):
    """Поля заказа, которые и сервис принимает, и возвращает."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    pet_id: int | None = Field(
        default_factory=lambda: random_number(1, 10),
        alias="petId",
        ge=1,
        description="Идентификатор заказываемого питомца",
    )
    quantity: int | None = Field(
        default_factory=lambda: random_number(1, 5),
        ge=1,
        description="Количество единиц товара",
    )
    ship_date: datetime | None = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        alias="shipDate",
        description="Дата доставки в формате ISO 8601",
    )
    status: OrderStatus | None = Field(
        default=OrderStatus.placed,
        description="Статус заказа: placed, approved или delivered",
    )
    complete: bool = Field(
        default=False,
        description="Признак выполненного заказа",
    )


class Order(OrderFields):
    """Ответ сервиса: заказ (`#/definitions/Order`)."""

    id: int | None = Field(
        default=None,
        description="Идентификатор заказа, присваивается сервисом",
    )


class NewOrder(OrderFields):
    """Тело запроса `POST /store/order` — создаваемый заказ."""


class Inventory(RootModel[dict[str, int]]):
    """Ответ `GET /store/inventory` — карта «статус питомца → количество»."""
