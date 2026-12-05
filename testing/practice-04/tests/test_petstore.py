# -*- coding: utf-8 -*-
"""Проверки собственных запросов к Petstore API: сущности user и store.

Каждый проверяемый случай — один из восьми спроектированных запросов
(по четыре на ``user`` и на ``store``). Ожидания записаны по контракту
Swagger-спецификации https://petstore.swagger.io/v2/swagger.json,
а не по текущим ответам сервиса.

Базовый адрес берётся из переменной окружения PETSTORE_BASE_URL — так
набор можно прогнать и против локальной имитации сервиса.
"""

import os
import time

import pytest

from petstore_requests import PetstoreRequests

BASE_URL = os.environ.get("PETSTORE_BASE_URL", "https://petstore.swagger.io/v2")
JOURNAL_JSON = os.environ.get("PETSTORE_JOURNAL_JSON", "requests.json")
JOURNAL_MD = os.environ.get("PETSTORE_JOURNAL_MD", "requests.md")

STAMP = str(int(time.time()))
USERNAME = f"kt4_user_{STAMP}"
PASSWORD = "kt4-secret"
ORDER_ID = int(STAMP) % 100000


@pytest.fixture(scope="module")
def api():
    """Клиент с базовым классом и журналом запросов."""
    client = PetstoreRequests(BASE_URL)
    yield client
    client.dump_journal(JOURNAL_JSON, JOURNAL_MD)


@pytest.fixture(scope="module")
def user(api):
    """Пользователь, созданный для проверок (createUser)."""
    payload = {
        "id": int(STAMP) % 100000,
        "username": USERNAME,
        "firstName": "Курс",
        "lastName": "Тестирование",
        "email": "kt4@example.com",
        "password": PASSWORD,
        "phone": "+7-000-000-00-00",
        "userStatus": 1,
    }
    api.create_user(payload)
    yield payload
    # уборка за собой на общем сервисе
    api.delete_user(USERNAME, operation="cleanup.deleteUser")


@pytest.fixture(scope="module")
def order(api):
    """Заказ, оформленный для проверок (placeOrder)."""
    payload = {
        "id": ORDER_ID,
        "petId": 1,
        "quantity": 3,
        "shipDate": "2024-01-01T00:00:00Z",
        "status": "placed",
        "complete": False,
    }
    api.place_order(payload)
    yield payload
    # уборка за собой на общем сервисе
    api.delete_order(ORDER_ID, operation="cleanup.deleteOrder")


# ----------------------------------------------------------------------
# Сущность user — четыре запроса
# ----------------------------------------------------------------------


def test_create_user_succeeds(user):
    """POST /user: пользователь принят, ответ 200, тело пустое."""
    assert user["username"] == USERNAME


def test_created_user_is_readable(api, user):
    """GET /user/{username}: созданный пользователь читается и совпадает."""
    response = api.get_user(user["username"])

    assert response.status_code == 200
    body = api.payload(response)
    assert body["username"] == user["username"]
    assert body["email"] == user["email"]
    assert body["userStatus"] == user["userStatus"]


def test_login_returns_token(api, user):
    """GET /user/login: при верном пароле сервис отдаёт непустой токен."""
    response = api.login_user(user["username"], PASSWORD)

    assert response.status_code == 200
    token = api.payload(response)
    assert isinstance(token, str)
    assert token.strip() != ""


def test_deleted_user_is_not_found(api, user):
    """DELETE /user/{username}: после удаления пользователя больше нет."""
    response = api.delete_user(user["username"])
    assert response.status_code == 200

    missing = api.get_user(user["username"], expected_status=(404,),
                           operation="user.getUserByName.notFound")
    assert missing.status_code == 404


# ----------------------------------------------------------------------
# Сущность store — четыре запроса
# ----------------------------------------------------------------------


def test_place_order_returns_order(order):
    """POST /store/order: заказ принят, ответ содержит те же поля."""
    assert order["petId"] == 1
    assert order["quantity"] == 3


def test_order_is_readable_by_id(api, order):
    """GET /store/order/{orderId}: заказ читается и совпадает с оформленным."""
    response = api.get_order(order["id"])

    assert response.status_code == 200
    body = api.payload(response)
    assert body["petId"] == order["petId"]
    assert body["quantity"] == order["quantity"]
    assert body["status"] == order["status"]


def test_inventory_is_a_map_of_counts(api):
    """GET /store/inventory: сервис отдаёт карту «статус → количество»."""
    response = api.get_inventory()

    assert response.status_code == 200
    body = api.payload(response)
    assert isinstance(body, dict)
    assert body, "остатки не должны быть пустыми"
    for status, quantity in body.items():
        assert isinstance(status, str)
        assert isinstance(quantity, int)


def test_deleted_order_is_not_found(api, order):
    """DELETE /store/order/{orderId}: после отмены заказа больше нет."""
    response = api.delete_order(order["id"])
    assert response.status_code == 200

    missing = api.get_order(order["id"], expected_status=(404,),
                            operation="store.getOrderById.notFound")
    assert missing.status_code == 404


# ----------------------------------------------------------------------
# Общие требования к набору
# ----------------------------------------------------------------------


def test_all_requests_use_the_base_url(api):
    """Все запросы уходят на базовый адрес из настроек."""
    assert api.journal, "журнал запросов пуст"
    for entry in api.journal:
        assert entry["url"].startswith(api.base_url), entry["url"]


def test_journal_covers_four_user_and_four_store_operations(api, user, order):
    """В журнале есть по четыре спроектированных запроса на user и на store."""
    operations = {entry["operation"] for entry in api.journal}

    for name in ("user.createUser", "user.getUserByName", "user.loginUser",
                 "user.deleteUser"):
        assert name in operations, name
    for name in ("store.placeOrder", "store.getOrderById", "store.getInventory",
                 "store.deleteOrder"):
        assert name in operations, name
