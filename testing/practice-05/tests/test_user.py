"""Тесты сущности `user`.

Каждый тест проверяет три вещи, как и требует подход к API-автотестам:
код ответа, тело ответа и его соответствие JSON-схеме.
"""

import allure
import pytest

from client.user_client import UserClient
from config.settings import Settings
from models.user import NewUser
from utils.assertions import (
    assert_empty_body,
    assert_json_schema,
    assert_login_token,
    assert_status,
    assert_user,
)
from utils.fakers import random_username

# Пользователь, который есть в любой инстанции Petstore.
DEFAULT_USER = "user1"
DEFAULT_PASSWORD = "12345"

pytestmark = [
    allure.tag("user"),
    allure.label("owner", "qa-automation"),
    allure.label("api", "petstore.swagger.io"),
]


@allure.title("Создание пользователя")
@allure.description(
    "POST /user создаёт пользователя. Сервис отвечает пустым телом, "
    "поэтому проверяем код ответа и пустое тело."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link("https://petstore.swagger.io/#/user/createUser", name="Спецификация")
def test_create_user(
    class_user_client: UserClient,
    settings: Settings,
) -> None:
    user = NewUser(username=random_username())

    response = class_user_client.create_user(user)

    assert_status(response, 200)
    assert_empty_body(response)

    # Тело запроса собрано из модели: в нём camelCase-имена полей.
    payload = user.model_dump(by_alias=True, exclude_none=True, mode="json")
    assert payload["username"] == user.username

    if settings.petstore_mutable:
        after = class_user_client.get_user(user.username)
        assert_status(after, 200)
        assert_user(class_user_client.json_or_none(after), user)


@allure.title("Чтение пользователя по логину")
@allure.description(
    "GET /user/{username} возвращает пользователя. Тело ответа проверяется "
    "по автогенерированной JSON-схеме и по модели User."
)
@allure.severity(allure.severity_level.BLOCKER)
@allure.link("https://petstore.swagger.io/#/user/getUserByName", name="Спецификация")
def test_get_user_by_username(
    class_user_client: UserClient,
    settings: Settings,
    function_user: NewUser,
) -> None:
    if settings.petstore_mutable:
        username = function_user.username
    else:
        username = DEFAULT_USER

    response = class_user_client.get_user(username)

    assert_status(response, 200)
    payload = class_user_client.json_or_none(response)
    assert_json_schema(payload, "user", settings.schemas_path)
    if settings.petstore_mutable:
        assert_user(payload, function_user)
    else:
        assert_user(payload)


@allure.title("Вход пользователя")
@allure.description(
    "GET /user/login возвращает токен строкой. Проверяем, что токен непустой "
    "и что сервис прислал положенные заголовки."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link("https://petstore.swagger.io/#/user/loginUser", name="Спецификация")
def test_login_user(
    class_user_client: UserClient,
    settings: Settings,
    function_user: NewUser,
) -> None:
    if settings.petstore_mutable:
        username = function_user.username
        password = function_user.password or DEFAULT_PASSWORD
    else:
        username = DEFAULT_USER
        password = DEFAULT_PASSWORD

    response = class_user_client.login_user(username, password)

    assert_status(response, 200)
    payload = class_user_client.json_or_none(response)
    assert_json_schema(payload, "login_token", settings.schemas_path)
    token = assert_login_token(payload)
    assert token
    allure.attach(
        f"X-Rate-Limit: {response.headers.get('X-Rate-Limit')}\n"
        f"X-Expires-After: {response.headers.get('X-Expires-After')}",
        name="Заголовки сессии",
        attachment_type=allure.attachment_type.TEXT,
    )


@allure.title("Удаление пользователя")
@allure.description(
    "DELETE /user/{username} удаляет пользователя, после чего чтение "
    "возвращает 404."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link("https://petstore.swagger.io/#/user/deleteUser", name="Спецификация")
def test_delete_user(
    class_user_client: UserClient,
    settings: Settings,
    function_user: NewUser,
) -> None:
    if not settings.petstore_mutable:
        pytest.skip("Удаление в общем сервисе изменило бы чужое состояние")

    response = class_user_client.delete_user(function_user.username)

    assert_status(response, 200)
    assert_empty_body(response)

    after = class_user_client.get_user(function_user.username)
    assert_status(after, 404)
