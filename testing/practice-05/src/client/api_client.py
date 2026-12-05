"""Базовый класс для клиентов API.

`APIClient` отвечает только за общение с сервисом: он ничего не знает ни о
сущностях, ни о токенах. Настройки подключения (base url, заголовки) задаются
уровнем ниже — в `HTTPClient`.
"""

from typing import Any

import httpx

from client.http_client import HTTPClient
from config.settings import Settings


class APIClient:
    """Общая часть клиентов: HTTP-клиент и настройки."""

    def __init__(self, http: HTTPClient, settings: Settings) -> None:
        self.http = http
        self.settings = settings

    @staticmethod
    def json_or_none(response: httpx.Response) -> Any:
        """Отдаёт разобранное тело ответа либо `None`, если тела нет."""
        if not response.content:
            return None
        try:
            return response.json()
        except ValueError:
            return None
