# -*- coding: utf-8 -*-
"""Собственные запросы к тестируемому Petstore API: сущности user и store.

Базовый класс для работы с API взят из репозитория с примерами
https://github.com/sadboy2001/api_testing (файл ``api_testing/base_request.py``) —
это та реализация, которую по заданию нужно переиспользовать. Здесь описаны
восемь собственных запросов: по четыре на сущность ``user`` и на сущность
``store``; все они строятся от ``BASE_URL``.

Чем базовой реализации пришлось коснуться (три отличия, все — из-за
контракта именно Petstore):

1. Базовый ``_request`` повторяет запрос, пока ответ не станет ``200``.
   Для проверки «после удаления» ожидается ``404``, и такой цикл не
   заканчивается никогда, поэтому здесь задано ожидаемое множество кодов
   и ограничено число попыток.
2. Базовый ``_request`` печатает ``response.json()``, а у ``createUser`` и
   ``deleteUser`` тело ответа пустое — такой вызов падает с JSONDecodeError.
   Здесь тело разбирается безопасно, пустой ответ даёт ``None``.
3. Базовый класс отправляет тело запроса как form-кодирование (``data=dict``),
   а ``createUser`` и ``placeOrder`` принимают только ``application/json``.
   Для них добавлена отправка JSON.

Всё остальное поведение базового класса сохранено: адрес собирается от
базового URL, каждый ответ печатается в консоль и попадает в журнал.
"""

import json
import time
from urllib.parse import urlencode

import requests

from base_request import BaseRequest

BASE_URL_PETSTORE = "https://petstore.swagger.io/v2"

# Текст для пустого тела ответа: у createUser и deleteUser его нет.
EMPTY_BODY = "(пусто)"


class PetstoreRequests(BaseRequest):
    """Восемь собственных запросов к Petstore API поверх базового класса."""

    def __init__(self, base_url=BASE_URL_PETSTORE, timeout=30, attempts=3):
        super().__init__(base_url)
        self.timeout = timeout
        self.attempts = attempts
        self.headers = {
            "Content-Type": "application/json",
            "api_key": "special-key",
        }
        self.journal = []

    # ------------------------------------------------------------------
    # Служебное: отправка запроса и журнал
    # ------------------------------------------------------------------

    def _request(self, url, request_type, data=None, expected_status=(200,),
                 json_body=None, operation="?"):
        """Отправляет запрос, повторяет его ограниченное число раз и пишет журнал."""
        response = None
        for attempt in range(1, self.attempts + 1):
            if request_type == "GET":
                response = requests.get(url, headers=self.headers, timeout=self.timeout)
            elif request_type == "POST":
                response = requests.post(url, data=data, json=json_body,
                                         headers=self.headers, timeout=self.timeout)
            elif request_type == "DELETE":
                response = requests.delete(url, headers=self.headers, timeout=self.timeout)
            else:
                raise ValueError("Метод не поддерживается базовым классом: " + request_type)

            if response.status_code in expected_status:
                break
            time.sleep(0.5)

        text = response.text.strip()
        body = self.payload(response)
        self.journal.append({
            "operation": operation,
            "method": request_type,
            "url": response.url,
            "status": response.status_code,
            "reason": response.reason,
            "request_body": json_body if json_body is not None else data,
            "response_body": body if body is not None else EMPTY_BODY,
        })

        # печать ответа — как в базовом классе, но без падения на пустом теле
        print(f"{request_type} {response.url}")
        print(f"  код: {response.status_code} {response.reason}")
        print(f"  тело: {text if text else EMPTY_BODY}")
        print("**********")
        return response

    @staticmethod
    def payload(response):
        """Тело ответа: None, если ответ пустой или не разбирается как JSON."""
        text = response.text.strip()
        if not text:
            return None
        try:
            return response.json()
        except ValueError:
            return text

    def dump_journal(self, path_json, path_md):
        """Сохраняет журнал запросов в JSON и в виде готовой таблицы Markdown."""
        with open(path_json, "w", encoding="utf-8") as handle:
            json.dump(self.journal, handle, ensure_ascii=False, indent=2)

        lines = [
            "| Операция | Метод | Адрес | Код | Тело запроса | Ключевое в ответе |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for entry in self.journal:
            request_body = entry["request_body"]
            if request_body is None:
                request_body = "—"
            elif isinstance(request_body, (dict, list)):
                request_body = json.dumps(request_body, ensure_ascii=False)
            response_body = entry["response_body"]
            if isinstance(response_body, (dict, list)):
                response_body = json.dumps(response_body, ensure_ascii=False)
            response_body = str(response_body)
            if len(response_body) > 160:
                response_body = response_body[:157] + "..."
            operation = entry["operation"]
            method = entry["method"]
            url = entry["url"]
            status = entry["status"]
            lines.append(
                f"| {operation} | {method} | {url} | {status} | {request_body} | {response_body} |"
            )
        with open(path_md, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")

    # ------------------------------------------------------------------
    # Сущность user — четыре запроса
    # ------------------------------------------------------------------

    def create_user(self, user, operation="user.createUser"):
        """POST /user — создать пользователя (createUser)."""
        return self._request(f"{self.base_url}/user", "POST",
                              json_body=user, operation=operation)

    def get_user(self, username, expected_status=(200,), operation="user.getUserByName"):
        """GET /user/{username} — получить пользователя по имени (getUserByName)."""
        return self._request(f"{self.base_url}/user/{username}", "GET",
                              expected_status=expected_status, operation=operation)

    def login_user(self, username, password, operation="user.loginUser"):
        """GET /user/login?username=&password= — войти и получить токен (loginUser)."""
        query = urlencode({"username": username, "password": password})
        return self._request(f"{self.base_url}/user/login?{query}", "GET",
                              operation=operation)

    def delete_user(self, username, operation="user.deleteUser"):
        """DELETE /user/{username} — удалить пользователя (deleteUser)."""
        return self._request(f"{self.base_url}/user/{username}", "DELETE",
                              expected_status=(200, 404), operation=operation)

    # ------------------------------------------------------------------
    # Сущность store — четыре запроса
    # ------------------------------------------------------------------

    def place_order(self, order, operation="store.placeOrder"):
        """POST /store/order — оформить заказ (placeOrder)."""
        return self._request(f"{self.base_url}/store/order", "POST",
                              json_body=order, operation=operation)

    def get_order(self, order_id, expected_status=(200,), operation="store.getOrderById"):
        """GET /store/order/{orderId} — получить заказ по номеру (getOrderById)."""
        return self._request(f"{self.base_url}/store/order/{order_id}", "GET",
                              expected_status=expected_status, operation=operation)

    def get_inventory(self, operation="store.getInventory"):
        """GET /store/inventory — остатки по статусам (getInventory)."""
        return self._request(f"{self.base_url}/store/inventory", "GET",
                              operation=operation)

    def delete_order(self, order_id, operation="store.deleteOrder"):
        """DELETE /store/order/{orderId} — отменить заказ (deleteOrder)."""
        return self._request(f"{self.base_url}/store/order/{order_id}", "DELETE",
                              expected_status=(200, 404), operation=operation)
