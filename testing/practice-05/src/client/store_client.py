"""Клиент сущности `store` — четыре операции из спецификации Petstore."""

import allure
import httpx

from client.api_client import APIClient
from models.order import NewOrder


class StoreClient(APIClient):
    """Операции тега `store`: placeOrder, getOrderById, getInventory, deleteOrder."""

    def place_order(self, order: NewOrder) -> httpx.Response:
        """`POST /store/order` — оформляет заказ."""
        with allure.step(f"Оформить заказ питомца {order.pet_id}"):
            return self.http.post(
                "/store/order",
                json=order.model_dump(by_alias=True, exclude_none=True, mode="json"),
            )

    def get_order(self, order_id: int) -> httpx.Response:
        """`GET /store/order/{orderId}` — возвращает заказ по идентификатору."""
        with allure.step(f"Прочитать заказ {order_id}"):
            return self.http.get(f"/store/order/{order_id}")

    @allure.step("Получить остатки")
    def get_inventory(self) -> httpx.Response:
        """`GET /store/inventory` — возвращает остатки по статусам."""
        return self.http.get("/store/inventory")

    def delete_order(self, order_id: int) -> httpx.Response:
        """`DELETE /store/order/{orderId}` — отменяет заказ."""
        with allure.step(f"Отменить заказ {order_id}"):
            return self.http.delete(f"/store/order/{order_id}")
