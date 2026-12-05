"""Проверки ответов: код, JSON-схема и содержимое.

Правило простое: если один и тот же набор проверок повторяется в разных
тестах, он живёт здесь, а не в теле теста. Тогда тест читается как список
сценариев, а детали проверок — как документация.
"""

import json
from pathlib import Path
from typing import Any, TypeVar

import allure
import jsonschema
from pydantic import BaseModel, ValidationError

from models.order import Inventory, Order
from models.user import LoginToken, NewUser, User
from utils.allure_helpers import attach_json

ModelT = TypeVar("ModelT", bound=BaseModel)


def load_schema(schema_name: str, schemas_dir: Path) -> dict[str, Any]:
    """Читает автогенерированную JSON-схему из каталога `schemas`."""
    path = schemas_dir / f"{schema_name}.schema.json"
    if not path.is_file():
        raise AssertionError(
            f"Схема «{schema_name}» не найдена: {path}. "
            "Сгенерируйте схемы командой: python -m tools.generate_schemas"
        )
    return json.loads(path.read_text(encoding="utf-8"))


@allure.step("Проверить код ответа {expected}")
def assert_status(response: Any, expected: int) -> None:
    """Проверяет HTTP-код ответа."""
    assert response.status_code == expected, (
        f"Ожидался код {expected}, сервис вернул {response.status_code}. "
        f"Тело ответа: {response.text[:500]!r}"
    )


@allure.step("Проверить пустое тело ответа")
def assert_empty_body(response: Any) -> None:
    """Проверяет, что тело ответа пустое (так отвечает `POST /user`)."""
    assert not response.content, (
        f"Ожидалось пустое тело ответа, получено: {response.text[:500]!r}"
    )


def assert_json_schema(payload: Any, schema_name: str, schemas_dir: Path) -> None:
    """Проверяет тело ответа по автогенерированной JSON-схеме."""
    with allure.step(f"Проверить JSON-схему «{schema_name}»"):
        schema = load_schema(schema_name, schemas_dir)
        try:
            jsonschema.validate(instance=payload, schema=schema)
        except jsonschema.ValidationError as error:
            raise AssertionError(
                f"Ответ не соответствует схеме «{schema_name}»: {error.message}"
            ) from error
        attach_json(f"Схема «{schema_name}»", schema)


def _validate(model: type[ModelT], payload: Any, name: str) -> ModelT:
    """Разбирает тело ответа моделью pydantic."""
    try:
        return model.model_validate(payload)
    except ValidationError as error:
        raise AssertionError(
            f"Ответ не соответствует модели {name}: {error}"
        ) from error


@allure.step("Проверить пользователя")
def assert_user(payload: Any, expected: User | NewUser | None = None) -> User:
    """Проверяет тело ответа по модели `User` и, если задано, сверяет логин."""
    user = _validate(User, payload, "User")
    if expected is not None and expected.username:
        assert user.username == expected.username, (
            f"Ожидался пользователь {expected.username!r}, сервис вернул {user.username!r}"
        )
    return user


@allure.step("Проверить заказ")
def assert_order(payload: Any, expected: Order | None = None) -> Order:
    """Проверяет тело ответа по модели `Order` и, если задано, сверяет заказ."""
    order = _validate(Order, payload, "Order")
    if expected is not None:
        if expected.pet_id is not None:
            assert order.pet_id == expected.pet_id, (
                f"Ожидался заказ питомца {expected.pet_id}, сервис вернул {order.pet_id}"
            )
        if expected.quantity is not None:
            assert order.quantity == expected.quantity, (
                f"Ожидалось количество {expected.quantity}, сервис вернул {order.quantity}"
            )
    return order


@allure.step("Проверить остатки")
def assert_inventory(payload: Any) -> Inventory:
    """Проверяет ответ `GET /store/inventory`: карта «статус → количество»."""
    inventory = _validate(Inventory, payload, "Inventory")
    assert inventory.root, "Ожидался непустой остаток, сервис вернул пустой"
    for status, amount in inventory.root.items():
        assert isinstance(amount, int) and amount >= 0, (
            f"Ожидалось неотрицательное количество для статуса {status!r}, получено {amount!r}"
        )
    return inventory


@allure.step("Проверить токен входа")
def assert_login_token(payload: Any) -> str:
    """Проверяет ответ `GET /user/login`: непустой токен строкой."""
    token = _validate(LoginToken, payload, "LoginToken").root
    assert token, "Ожидался непустой токен, сервис вернул пустую строку"
    return token
