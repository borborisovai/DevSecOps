"""Фикстуры набора.

В имени фикстуры зашит её скоуп: `class_` — на класс, `function_` — на тест.
Так скоуп виден прямо в коде, и его не нужно искать в декораторе.
"""

import pytest

from client.http_client import HTTPClient
from client.store_client import StoreClient
from client.user_client import UserClient
from config.settings import Settings
from models.order import NewOrder, Order
from models.user import NewUser
from utils.fakers import random_username


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Настройки набора: читаются из `.env` и переменных окружения."""
    return Settings()


@pytest.fixture(scope="class")
def class_http_client(settings: Settings) -> HTTPClient:
    """HTTP-клиент на класс: соединения переиспользуются между тестами."""
    with HTTPClient(settings) as client:
        yield client


@pytest.fixture(scope="class")
def class_user_client(class_http_client: HTTPClient, settings: Settings) -> UserClient:
    """Клиент сущности `user` на класс."""
    return UserClient(class_http_client, settings)


@pytest.fixture(scope="class")
def class_store_client(class_http_client: HTTPClient, settings: Settings) -> StoreClient:
    """Клиент сущности `store` на класс."""
    return StoreClient(class_http_client, settings)


@pytest.fixture(scope="function")
def function_user(class_user_client: UserClient, settings: Settings) -> NewUser:
    """Пользователь на тест: создаётся перед тестом и удаляется после него."""
    user = NewUser(username=random_username())
    if settings.petstore_mutable:
        class_user_client.create_user(user)
    yield user
    if settings.petstore_mutable:
        class_user_client.delete_user(user.username)


@pytest.fixture(scope="function")
def function_order(class_store_client: StoreClient, settings: Settings) -> Order:
    """Заказ на тест: создаётся перед тестом и отменяется после него."""
    order = NewOrder()
    if not settings.petstore_mutable:
        yield order
        return

    response = class_store_client.place_order(order)
    created = class_store_client.json_or_none(response) or {}
    created_order = Order.model_validate(
        {**order.model_dump(by_alias=True), **created}
    )
    yield created_order
    if created.get("id") is not None:
        class_store_client.delete_order(int(created["id"]))
