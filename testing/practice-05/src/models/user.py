"""Модели пользователя Petstore.

Контракт взят из Swagger-спецификации (`#/definitions/User`): сервис
использует `camelCase` (`firstName`, `lastName`, `userStatus`), а внутри
Python удобнее работать в `snake_case` — за это отвечает `alias` у полей.
"""

from pydantic import BaseModel, ConfigDict, Field, RootModel

from utils.fakers import random_email, random_phone, random_username


class UserFields(BaseModel):
    """Поля пользователя, которые и сервис принимает, и возвращает."""

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    username: str = Field(
        default_factory=random_username,
        alias="username",
        min_length=1,
        max_length=50,
        description="Логин пользователя, уникальное имя",
    )
    first_name: str | None = Field(
        default_factory=random_username,
        alias="firstName",
        max_length=50,
        description="Имя пользователя",
    )
    last_name: str | None = Field(
        default_factory=random_username,
        alias="lastName",
        max_length=50,
        description="Фамилия пользователя",
    )
    email: str | None = Field(
        default_factory=random_email,
        description="Электронная почта пользователя",
    )
    password: str | None = Field(
        default_factory=random_username,
        max_length=64,
        description="Пароль пользователя",
    )
    phone: str | None = Field(
        default_factory=random_phone,
        max_length=20,
        description="Телефон пользователя",
    )
    user_status: int | None = Field(
        default=None,
        alias="userStatus",
        ge=0,
        description="Статус пользователя: 0 — свободен, 1 — подтверждён",
    )


class User(UserFields):
    """Ответ сервиса: пользователь (`#/definitions/User`)."""

    id: int | None = Field(
        default=None,
        description="Идентификатор пользователя, присваивается сервисом",
    )


class NewUser(UserFields):
    """Тело запроса `POST /user` — создаваемый пользователь."""

    user_status: int | None = Field(
        default=1,
        alias="userStatus",
        ge=0,
        description="Статус создаваемого пользователя",
    )


class LoginToken(RootModel[str]):
    """Ответ `GET /user/login` — токен приходит строкой."""
