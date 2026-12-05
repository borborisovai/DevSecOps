"""Помощники для оформления отчёта Allure.

Всё, что может пригодиться при разборе теста, прикрепляется к отчёту:
тело запроса, тело ответа, заголовки, схема ответа.
"""

import json
from typing import Any

import allure
from allure_commons.types import AttachmentType


def attach_text(name: str, text: str) -> None:
    """Прикрепляет текст к отчёту."""
    allure.attach(text, name=name, attachment_type=AttachmentType.TEXT)


def attach_json(name: str, payload: Any) -> None:
    """Прикрепляет JSON к отчёту."""
    allure.attach(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        name=name,
        attachment_type=AttachmentType.JSON,
    )


def attach_request(
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    body: Any = None,
) -> None:
    """Прикрепляет к отчёту сведения о запросе."""
    lines = [f"{method} {url}"]
    if headers:
        lines.append("")
        lines.append("Заголовки запроса:")
        lines.extend(f"  {name}: {value}" for name, value in headers.items())
    if body is not None:
        lines.append("")
        lines.append("Тело запроса:")
        lines.append(json.dumps(body, ensure_ascii=False, indent=2, default=str))
    attach_text("Запрос", "\n".join(lines))


def attach_response(response: Any) -> None:
    """Прикрепляет к отчёту сведения об ответе."""
    lines = [f"HTTP {response.status_code}", ""]
    lines.append("Заголовки ответа:")
    lines.extend(f"  {name}: {value}" for name, value in response.headers.items())
    body = response.text
    lines.append("")
    lines.append("Тело ответа:")
    lines.append(body if body else "(пусто)")
    attach_text("Ответ", "\n".join(lines))
