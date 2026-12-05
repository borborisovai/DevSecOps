"""Тесты сущности `store`.

Заказы и остатки — сущности, у которых есть идентификатор, поэтому здесь
проверяются все три вещи: код ответа, тело ответа и JSON-схема.
"""

import allure
import pytest

from client.store_client import StoreClient
from config.settings import Settings
from models.order import NewOrder
from utils.assertions import (
    assert_empty_body,
    assert_inventory,
    assert_json_schema,
    assert_order,
    assert_status,
)

# Заказ, который есть в любой инстанции Petstore.
DEFAULT_ORDER_ID = 1

pytestmark = [
    allure.tag("store"),
    allure.label("owner", "qa-automation"),
    allure.label("api", "petstore.swagger.io"),
]


@allure.title("Оформление заказа")
@allure.description(
    "POST /store/order оформляет заказ. Тело запроса собирается из модели "
    "NewOrder, тело ответа проверяется по схеме заказа."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link("https://petstore.swagger.io/#/store/placeOrder", name="Спецификация")
def test_place_order(
    class_store_client: StoreClient,
    settings: Settings,
) -> None:
    order = NewOrder()

    response = class_store_client.place_order(order)

    assert_status(response, 200)
    payload = class_store_client.json_or_none(response)
    assert_json_schema(payload, "order", settings.schemas_path)
    created = assert_order(payload)
    assert created.pet_id == order.pet_id
    assert created.quantity == order.quantity


@allure.title("Чтение заказа по идентификатору")
@allure.description(
    "GET /store/order/{orderId} возвращает заказ. Проверяем код, тело и "
    "соответствие JSON-схеме."
)
@allure.severity(allure.severity_level.BLOCKER)
@allure.link("https://petstore.swagger.io/#/store/getOrderById", name="Спецификация")
def test_get_order_by_id(
    class_store_client: StoreClient,
    settings: Settings,
) -> None:
    response = class_store_client.get_order(DEFAULT_ORDER_ID)

    assert_status(response, 200)
    payload = class_store_client.json_or_none(response)
    assert_json_schema(payload, "order", settings.schemas_path)
    order = assert_order(payload)
    assert order.id == DEFAULT_ORDER_ID


@allure.title("Остатки по статусам")
@allure.description(
    "GET /store/inventory возвращает карту «статус → количество». "
    "Значения в карте — целые неотрицательные числа."
)
@allure.severity(allure.severity_level.NORMAL)
@allure.link("https://petstore.swagger.io/#/store/getInventory", name="Спецификация")
def test_get_inventory(
    class_store_client: StoreClient,
    settings: Settings,
) -> None:
    response = class_store_client.get_inventory()

    assert_status(response, 200)
    payload = class_store_client.json_or_none(response)
    assert_json_schema(payload, "inventory", settings.schemas_path)
    inventory = assert_inventory(payload)
    assert all(status for status in inventory.root)


@allure.title("Отмена заказа")
@allure.description(
    "DELETE /store/order/{orderId} отменяет заказ, после чего чтение "
    "возвращает 404."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link("https://petstore.swagger.io/#/store/deleteOrder", name="Спецификация")
def test_delete_order(
    class_store_client: StoreClient,
    settings: Settings,
) -> None:
    if not settings.petstore_mutable:
        pytest.skip("Отмена в общем сервисе изменила бы чужое состояние")

    created = class_store_client.json_or_none(
        class_store_client.place_order(NewOrder())
    )
    order_id = int(created["id"])

    response = class_store_client.delete_order(order_id)

    assert_status(response, 200)
    assert_empty_body(response)

    after = class_store_client.get_order(order_id)
    assert_status(after, 404)
