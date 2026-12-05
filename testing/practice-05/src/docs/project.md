# Сложные тесты API: Allure и pydantic на примере Petstore

Набор API-автотестов для [petstore.swagger.io](https://petstore.swagger.io/):
оформление отчёта через **Allure**, валидация ответов и автогенерация
JSON-схем и тестовых данных через **pydantic**.

Проект — из тех же восьми операций, что и в работе «Работа с API» (по четыре
на сущности `user` и `store`), но написан заново на стеке, который требует
задание.

## Возможности

| Требование к автотестам | Как закрыто |
| --- | --- |
| Проверять код ответа, тело ответа и JSON-схему | `utils/assertions.py`: `assert_status`, `assert_json_schema`, проверки по моделям pydantic |
| Тесты должны читаться и сопровождаться | Слои разделены (настройки → модели → клиент → проверки → тесты), у полей моделей и тестов есть описания |
| JSON-схема и тестовые данные генерируются автоматически | `tools/generate_schemas.py` (схемы и примеры данных), `tools/generate_models.py` (модели из документации API) |
| Отчёт должен быть читаемым | `reports/allure-report.html`: шаги, вложения с запросами и ответами, ссылки на спецификацию |

## Структура

```
config/settings.py      настройки: pydantic-settings, читает .env и переменные окружения
models/user.py          модели пользователя: alias, описания полей, генераторы данных
models/order.py         модели заказа, статусы заказа, остатки (RootModel)
utils/fakers.py         генераторы случайных тестовых данных
utils/assertions.py     общие проверки: код, JSON-схема, содержимое ответа
utils/allure_helpers.py прикрепление запросов и ответов к отчёту
client/http_client.py   httpx-клиент: каждый запрос — шаг Allure с вложениями
client/api_client.py    базовый класс клиента API
client/user_client.py   четыре операции сущности user
client/store_client.py  четыре операции сущности store
tests/conftest.py       фикстуры: class_ — на класс, function_ — на тест
tests/test_user.py      четыре теста сущности user
tests/test_store.py     четыре теста сущности store
tools/generate_schemas.py  JSON-схемы и примеры данных из моделей
tools/generate_models.py   модели pydantic из документации API (Swagger)
tools/allure_report.py     HTML-отчёт из результатов Allure
mock/petstore_mock.py   локальная имитация сервиса по той же спецификации
docs/petstore-swagger.json  документация API, из которой всё генерируется
```

## Запуск

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e .                       # зависимости
pip install "datamodel-code-generator>=0.25"   # необязательно: генерация моделей

python -m tools.generate_schemas        # schemas/ и data/
python -m tools.generate_models         # models/generated/

pytest -v --alluredir=reports/allure-results
python -m tools.allure_report           # reports/allure-report.html
```

Чтобы прогнать против локальной имитации (настоящий сервис недоступен из
части окружений):

```bash
python mock/petstore_mock.py 5058 &
BASE_URL=http://127.0.0.1:5058/v2 PETSTORE_MUTABLE=true pytest -v
```

## Настройки

Читаются из `.env` и из переменных окружения (`config/settings.py`):

| Переменная | По умолчанию | Значение |
| --- | --- | --- |
| `BASE_URL` | `https://petstore.swagger.io/v2` | базовый url тестируемого API |
| `API_KEY` | `special-key` | ключ доступа |
| `TIMEOUT` | `10` | таймаут запросов, секунды |
| `PETSTORE_MUTABLE` | `true` | хранит ли сервис созданные объекты |

У публичного Petstore состояние общее, поэтому там `PETSTORE_MUTABLE=false`:
проверки, которые создают и удаляют объекты, пропускаются, а чтение идёт по
штатным `user1` и заказу `1`.

## Что проверяют тесты

| Сущность | Операция | Метод и адрес | Проверки |
| --- | --- | --- | --- |
| user | createUser | `POST /user` | код 200, пустое тело |
| user | getUserByName | `GET /user/{username}` | код 200, JSON-схема `user`, модель `User`, совпадение логина |
| user | loginUser | `GET /user/login` | код 200, JSON-схема `login_token`, непустой токен, заголовки сессии |
| user | deleteUser | `DELETE /user/{username}` | код 200, пустое тело, чтение после удаления даёт 404 |
| store | placeOrder | `POST /store/order` | код 200, JSON-схема `order`, модель `Order`, совпадение полей |
| store | getOrderById | `GET /store/order/{orderId}` | код 200, JSON-схема `order`, модель `Order` |
| store | getInventory | `GET /store/inventory` | код 200, JSON-схема `inventory`, неотрицательные количества |
| store | deleteOrder | `DELETE /store/order/{orderId}` | код 200, пустое тело, чтение после отмены даёт 404 |
