"""HTTP-клиент: httpx плюс прозрачные шаги Allure.

Каждый запрос попадает в отчёт отдельным шагом, а его тело и заголовки —
вложениями. Поэтому в отчёте видно не только «тест упал», но и с каким
запросом это произошло.
"""

from typing import Any

import allure
import httpx

from config.settings import Settings
from utils.allure_helpers import attach_request, attach_response


class HTTPClient(httpx.Client):
    """Тонкая надстройка над `httpx.Client` с интеграцией Allure."""

    def __init__(self, settings: Settings, **kwargs: Any) -> None:
        super().__init__(
            base_url=settings.base_url,
            headers=settings.headers,
            timeout=settings.timeout,
            **kwargs,
        )

    def get(self, url: str, **kwargs: Any) -> httpx.Response:
        """GET-запрос."""
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> httpx.Response:
        """POST-запрос."""
        return self.request("POST", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        """DELETE-запрос."""
        return self.request("DELETE", url, **kwargs)

    def request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        """Выполняет запрос и прикрепляет его детали к отчёту."""
        with allure.step(f"HTTP {method} {url}"):
            response = super().request(method, url, **kwargs)
            attach_request(
                method,
                str(response.request.url),
                dict(response.request.headers),
                kwargs.get("json"),
            )
            attach_response(response)
            return response
