"""Генераторы случайных тестовых данных.

Значения по умолчанию у полей моделей pydantic ссылаются на эти функции,
поэтому тестовые данные появляются сами — их не нужно заводить руками.
В продакшене на этом месте обычно стоит библиотека `faker`.
"""

import random
import string


def random_number(start: int = 100, end: int = 1000) -> int:
    """Случайное целое число в диапазоне `[start, end]`."""
    return random.randint(start, end)


def random_string(start: int = 9, end: int = 15) -> str:
    """Случайная строка из латинских букв и цифр."""
    return "".join(
        random.choice(string.ascii_letters + string.digits)
        for _ in range(random.randint(start, end))
    )


def random_list_of_strings(start: int = 9, end: int = 15) -> list[str]:
    """Случайный список строк."""
    return [random_string() for _ in range(random.randint(start, end))]


def random_username(prefix: str = "qa") -> str:
    """Логин пользователя: префикс и случайный номер — чтобы не было совпадений."""
    return f"{prefix}{random_number(100000, 999999)}"


def random_email(username: str | None = None) -> str:
    """Электронная почта на основе логина."""
    return f"{username or random_username()}@example.com"


def random_phone() -> str:
    """Телефон в формате, похожем на реальный."""
    return f"+7{random_number(900, 999)}{random_number(100, 999)}{random_number(10, 99)}"
