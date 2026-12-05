#!/usr/bin/env python3
"""Локальная имитация Petstore API v2 — нужна, чтобы прогнать набор запросов
без доступа в интернет.

Реализованы те же операции, что и в реальном сервисе
(https://petstore.swagger.io/v2/swagger.json), с теми же кодами ответа и
формами тел:

  POST   /v2/user                 -> 200, пустое тело
  GET    /v2/user/{username}      -> 200 User | 404
  GET    /v2/user/login?...       -> 200 "токен" | 400
  DELETE /v2/user/{username}      -> 200 {"code":200,"type":"unknown","message":...}
  POST   /v2/store/order          -> 200 Order
  GET    /v2/store/order/{id}     -> 200 Order | 404
  GET    /v2/store/inventory      -> 200 {"available": 5, ...}
  DELETE /v2/store/order/{id}     -> 200 {"code":200,"type":"unknown","message":...}

Запуск: python mock_petstore.py [порт]   (по умолчанию 5056)
"""

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

USERS = {}
ORDERS = {}
NEXT_TOKEN = [1]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    # ------------------------------------------------------------------
    def _send(self, code, payload=None, content_type="application/json"):
        body = b"" if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        if payload is None:
            self.send_header("Content-Length", "0")
        else:
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def _error(self, code, message):
        self._send(code, {"code": code, "type": "error", "message": message})

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    # ------------------------------------------------------------------
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/v2/store/inventory":
            return self._send(200, {"available": 5, "pending": 2, "sold": 1})

        if path == "/v2/user/login":
            params = parse_qs(parsed.query)
            username = params.get("username", [""])[0]
            password = params.get("password", [""])[0]
            user = USERS.get(username)
            if not user or user.get("password") != password:
                return self._error(400, "Invalid username/password supplied")
            token = f"kt4-token-{NEXT_TOKEN[0]}"
            NEXT_TOKEN[0] += 1
            return self._send(200, token, content_type="application/json")

        match = re.fullmatch(r"/v2/user/([^/]+)", path)
        if match:
            username = match.group(1)
            user = USERS.get(username)
            if not user:
                return self._error(404, "User not found")
            return self._send(200, user)

        match = re.fullmatch(r"/v2/store/order/(\d+)", path)
        if match:
            order = ORDERS.get(int(match.group(1)))
            if not order:
                return self._error(404, "Order not found")
            return self._send(200, order)

        if path == "/v2/pet/1":
            return self._send(200, {"id": 1, "name": "doggie", "status": "available",
                                    "photoUrls": ["string"], "tags": []})

        return self._error(404, "not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/v2/user":
            payload = self._read_json()
            username = payload.get("username")
            if not username:
                return self._error(400, "Invalid user supplied")
            USERS[username] = payload
            return self._send(200)  # тело ответа пустое, как у настоящего сервиса

        if path == "/v2/store/order":
            payload = self._read_json()
            order_id = int(payload.get("id") or len(ORDERS) + 1)
            payload["id"] = order_id
            ORDERS[order_id] = payload
            return self._send(200, payload)

        if path == "/v2/store/inventory":
            payload = self._read_json()
            return self._send(200, payload)

        return self._error(404, "not found")

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        match = re.fullmatch(r"/v2/user/([^/]+)", path)
        if match:
            username = match.group(1)
            if username not in USERS:
                return self._error(404, "User not found")
            del USERS[username]
            return self._send(200, {"code": 200, "type": "unknown", "message": username})

        match = re.fullmatch(r"/v2/store/order/(\d+)", path)
        if match:
            order_id = int(match.group(1))
            if order_id not in ORDERS:
                return self._error(404, "Order not found")
            del ORDERS[order_id]
            return self._send(200, {"code": 200, "type": "unknown", "message": str(order_id)})

        return self._error(404, "not found")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5056
    print(f"Имитация Petstore API: http://127.0.0.1:{port}/v2", flush=True)
    # ThreadingHTTPServer: иначе keep-alive от requests блокирует сервер
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
