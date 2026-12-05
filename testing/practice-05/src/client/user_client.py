"""Клиент сущности `user` — четыре операции из спецификации Petstore."""

import allure
import httpx

from client.api_client import APIClient
from models.user import NewUser


class UserClient(APIClient):
    """Операции тега `user`: createUser, getUserByName, loginUser, deleteUser."""

    def create_user(self, user: NewUser) -> httpx.Response:
        """`POST /user` — создаёт пользователя."""
        with allure.step(f"Создать пользователя {user.username}"):
            return self.http.post(
                "/user",
                json=user.model_dump(by_alias=True, exclude_none=True, mode="json"),
            )

    def get_user(self, username: str) -> httpx.Response:
        """`GET /user/{username}` — возвращает пользователя по логину."""
        with allure.step(f"Прочитать пользователя {username}"):
            return self.http.get(f"/user/{username}")

    def login_user(self, username: str, password: str) -> httpx.Response:
        """`GET /user/login` — возвращает токен сессии."""
        with allure.step(f"Войти под именем {username}"):
            return self.http.get(
                "/user/login",
                params={"username": username, "password": password},
            )

    def delete_user(self, username: str) -> httpx.Response:
        """`DELETE /user/{username}` — удаляет пользователя."""
        with allure.step(f"Удалить пользователя {username}"):
            return self.http.delete(f"/user/{username}")
