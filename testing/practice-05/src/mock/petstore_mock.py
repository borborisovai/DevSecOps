"""Локальная имитация Petstore v2.

Нужна, когда настоящий сервис недоступен (или когда не хочется трогать
общее состояние публичного Petstore). Контракт взят из Swagger-описания
`docs/petstore-swagger.json`: те же пути, коды ответов и форма тел.

Запуск:  python mock/petstore_mock.py [порт]
"""

import json
import sys
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

CONTRACT_FILE = Path(__file__).resolve().parent.parent / "docs" / "petstore-swagger.json"

DEFAULT_PASSWORD = "12345"
ORDER_STATUSES = ("placed", "approved", "delivered")


def build_users() -> dict[str, dict]:
    """Штатные пользователи, как в публичном Petstore."""
    return {
        f"user{index}": {
            "id": index,
            "username": f"user{index}",
            "firstName": "John",
            "lastName": "James",
            "email": f"user{index}@example.com",
            "password": DEFAULT_PASSWORD,
            "phone": "12345",
            "userStatus": 1,
        }
        for index in range(1, 11)
    }


def build_orders() -> dict[int, dict]:
    """Штатные заказы: идентификаторы от 1 до 10."""
    return {
        index: {
            "id": index,
            "petId": index,
            "quantity": 1,
            "shipDate": "2024-01-01T00:00:00.000Z",
            "status": "placed",
            "complete": False,
        }
        for index in range(1, 11)
    }


class PetstoreState:
    """Состояние имитации: пользователи, заказы, остатки."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.users = build_users()
        self.orders = build_orders()
        self.inventory = {"available": 12, "pending": 4, "sold": 7}
        self.next_order_id = max(self.orders) + 1


class PetstoreHandler(BaseHTTPRequestHandler):
    """Обработчик запросов к имитации Petstore."""

    protocol_version = "HTTP/1.1"
    state = PetstoreState()

    # --- вспомогательные методы ----------------------------------------

    def log_message(self, fmt: str, *args: object) -> None:
        """Тихий лог: вывод перехватывает скрипт-оркестратор."""
        return

    def _send(self, code: int, payload: object = None, headers: dict | None = None) -> None:
        """Отправляет ответ."""
        body = b"" if payload is None else json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _error(self, code: int, message: str) -> None:
        """Отправляет ошибку в формате Petstore."""
        self._send(code, {"code": code, "type": "error", "message": message})

    def _read_json(self) -> dict | None:
        """Читает JSON-тело запроса."""
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    # --- GET ------------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 - имя задано базовым классом
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/v2/store/inventory":
            with self.state.lock:
                self._send(200, dict(self.state.inventory))
            return

        if path == "/v2/user/login":
            username = (query.get("username") or [""])[0]
            password = (query.get("password") or [""])[0]
            with self.state.lock:
                user = self.state.users.get(username)
            if not user or user.get("password") != password:
                self._error(400, "Invalid username/password supplied")
                return
            expires = datetime.now(timezone.utc) + timedelta(minutes=30)
            token = f"token-{username}-{int(datetime.now(timezone.utc).timestamp())}"
            self._send(
                200,
                token,
                headers={
                    "X-Expires-After": expires.strftime("%a, %d %b %Y %H:%M:%S GMT"),
                    "X-Rate-Limit": "5000",
                },
            )
            return

        if path.startswith("/v2/user/"):
            username = path[len("/v2/user/"):]
            with self.state.lock:
                user = self.state.users.get(username)
            if not user:
                self._error(404, "User not found")
                return
            self._send(200, user)
            return

        if path.startswith("/v2/store/order/"):
            raw_id = path[len("/v2/store/order/"):]
            if not raw_id.isdigit():
                self._error(400, "Invalid ID supplied")
                return
            order_id = int(raw_id)
            with self.state.lock:
                order = self.state.orders.get(order_id)
            if not order:
                self._error(404, "Order not found")
                return
            self._send(200, order)
            return

        if path == "/v2/swagger.json":
            self._send(200, json.loads(CONTRACT_FILE.read_text(encoding="utf-8")))
            return

        self._error(404, "not found")

    # --- POST -----------------------------------------------------------

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path == "/v2/user":
            payload = self._read_json()
            if not payload or not payload.get("username"):
                self._error(400, "Invalid user supplied")
                return
            with self.state.lock:
                self.state.users[payload["username"]] = payload
            self._send(200)
            return

        if path == "/v2/store/order":
            payload = self._read_json()
            if not payload:
                self._error(400, "Invalid Order")
                return
            with self.state.lock:
                order_id = self.state.next_order_id
                self.state.next_order_id += 1
                stored = dict(payload)
                stored["id"] = order_id
                stored.setdefault("status", "placed")
                stored.setdefault("complete", False)
                self.state.orders[order_id] = stored
            self._send(200, stored)
            return

        self._error(404, "not found")

    # --- DELETE ---------------------------------------------------------

    def do_DELETE(self) -> None:  # noqa: N802
        path = urlparse(self.path).path

        if path.startswith("/v2/user/"):
            username = path[len("/v2/user/"):]
            with self.state.lock:
                exists = username in self.state.users
                if exists:
                    del self.state.users[username]
            if not exists:
                self._error(404, "User not found")
                return
            self._send(200)
            return

        if path.startswith("/v2/store/order/"):
            raw_id = path[len("/v2/store/order/"):]
            if not raw_id.isdigit():
                self._error(400, "Invalid ID supplied")
                return
            order_id = int(raw_id)
            with self.state.lock:
                exists = order_id in self.state.orders
                if exists:
                    del self.state.orders[order_id]
            if not exists:
                self._error(404, "Order not found")
                return
            self._send(200)
            return

        self._error(404, "not found")


def main(argv: list[str]) -> int:
    port = int(argv[0]) if argv else 5058
    server = ThreadingHTTPServer(("0.0.0.0", port), PetstoreHandler)
    print(f"Имитация Petstore API: http://127.0.0.1:{port}/v2", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
