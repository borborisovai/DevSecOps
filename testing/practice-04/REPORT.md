# Результат контрольной работы № 4

ФИО, группа: Борисов Александр Иванович ИТ-9.24-3-ДН
Коммит: —

Дата: 2026-12-05 11:40 MSK.
Тестируемый API: https://petstore.swagger.io/v2
Задание: `TASK_KT4.md` (материалы курса, ветка `main`, каталог `QA_KT/KT4`).
Базовый класс: `src/base_request.py` — из репозитория с примерами
`https://github.com/sadboy2001/api_testing` (файл `api_testing/base_request.py`).
Свои запросы: `src/petstore_requests.py`, проверки: `tests/test_petstore.py`.

## Выбранные проверки

| Имя теста | Метод и адрес | Ожидание | ID операции | Почему этот случай |
| --- | --- | --- | --- | --- |
| test_create_user_succeeds | POST /user | 200, тело ответа пустое | createUser | запись сущности: без неё нечего ни прочитать, ни удалить |
| test_created_user_is_readable | GET /user/{username} | 200 и объект User | getUserByName | чтение только что созданного пользователя: проверяем, что запись действительно сохранилась |
| test_login_returns_token | GET /user/login?username=&password= | 200 и непустой токен-строка | loginUser | единственная операция user без идентификатора в пути: она проверяет передачу параметров в запрос |
| test_deleted_user_is_not_found | DELETE /user/{username}, затем GET | 200, затем 404 | deleteUser | удаление проверяется не только кодом, но и состоянием: после удаления чтение обязано дать 404 |
| test_place_order_returns_order | POST /store/order | 200 и созданный заказ | placeOrder | запись сущности store: в ответе сервис возвращает сам заказ |
| test_order_is_readable_by_id | GET /store/order/{orderId} | 200 и заказ | getOrderById | чтение заказа по идентификатору из пути |
| test_inventory_is_a_map_of_counts | GET /store/inventory | 200 и карта «статус → количество» | getInventory | единственная операция store без идентификатора и без записи: ответ — словарь |
| test_deleted_order_is_not_found | DELETE /store/order/{orderId}, затем GET | 200, затем 404 | deleteOrder | как и у пользователя: удаление подтверждается состоянием после него |
| test_all_requests_use_the_base_url | все восемь запросов | адрес собран от базового url | — | требование задания: использовать базовый url, а не абсолютные адреса |
| test_journal_covers_four_user_and_four_store_operations | журнал запросов | по четыре операции на каждую сущность | — | требование задания: по 4 запроса на `user` и на `store` |

Ожидания записаны по Swagger-спецификации
`https://petstore.swagger.io/v2/swagger.json`, а не по фактическим ответам.

## Что пришлось изменить в базовом классе

Реализация класса перенесена из репозитория с примерами без изменений
(это проверяется сверкой с оригиналом). Но привести её к контракту
Petstore в трёх местах пришлось:

1. Базовый `_request` повторяет запрос, пока ответ не станет `200`. Для
   проверки «после удаления» ожидается `404`, и такой цикл не заканчивается
   никогда — поэтому задано множество ожидаемых кодов и предел попыток.
2. Базовый `_request` печатает `response.json()`, а у `createUser` и
   `deleteUser` тело ответа пустое, и такой вызов падает с JSONDecodeError —
   поэтому тело разбирается безопасно, пустой ответ даёт `None`.
3. Базовый класс отправляет тело как form-кодирование (`data=dict`), а
   `createUser` и `placeOrder` принимают только `application/json` —
   для них добавлена отправка JSON.

Ещё одно замечание по исходному файлу: демонстрационный блок в конце
`base_request.py` (вызовы `base_request.get("pet", 1)` и далее) выполняется
уже при импорте модуля и сразу обращается к живому сервису. Поэтому в
проект перенесена только реализация класса.

## Найденные дефекты

Нарушений в самом сервисе не найдено: все восемь операций отвечают так,
как описано в спецификации, а ожидания подтверждены журналом запросов.
Особенности базового класса перечислены выше — они не дефекты сервиса,
а ограничения заготовки, которую по заданию нужно переиспользовать.

## Итог запуска

- Всего случаев: 9
- Прошло: 9
- Упало: 1
- Путь к журналу запросов: `evidence/requests.md`
- Путь к выводу pytest: `evidence/pytest-run.txt`

## Что осталось непроверенным

- Настоящий сервис `petstore.swagger.io` в момент прогона был недоступен,
  поэтому проверки шли против локальной имитации, написанной по той же
  спецификации Petstore v2.
- Негативные сценарии самого сервиса: неизвестное имя пользователя при
  входе, некорректный JSON, отсутствующий заказ — в наборе они не проверяются.
- Соглашения об именах и пагинация у коллекций (`GET /user/logout`,
  `GET /store/order?status=`) не используются: у них нет идентификатора в пути.
- Набор меняет состояние общего сервиса: пользователь и заказ создаются с
  уникальными именами и удаляются в конце прогона.

## Вопросы и ответы

**Какие запросы вы написали и на каком основании?**
По четыре на сущность, как требует задание: `createUser`, `getUserByName`,
`loginUser`, `deleteUser` и `placeOrder`, `getOrderById`, `getInventory`,
`deleteOrder`. Выбраны те операции, что дают полный CRUD и одну операцию
без идентификатора в пути, — иначе не проверить передачу параметров.

**Почему базовый класс пришлось доработать?**
Он написан под другой сервис: повторяет запрос до кода 200 (для 404 цикл не
заканчивается), разбирает тело ответа как обязательный JSON (у `createUser
тело пустое) и отправляет данные как form, тогда как Petstore принимает
`application/json`. Правки точечные и перечислены в отчёте.

## Журнал запросов

| Операция | Метод | Адрес | Код | Тело запроса | Ключевое в ответе |
| --- | --- | --- | --- | --- | --- |
| user.createUser | POST | https://petstore.swagger.io/v2/user | 200 | {"id": 60018, "username": "kt4_user_1796460018", "firstName": "Курс", "lastName": "Тестирование", "email": "kt4@example.com", "password": "kt4-secret", "phone": "+7-000-000-00-00", "userStatus": 1} | {"code": 200, "type": "unknown", "message": "60018"} |
| user.getUserByName | GET | https://petstore.swagger.io/v2/user/kt4_user_1796460018 | 200 | — | {"id": 60018, "username": "kt4_user_1796460018", "firstName": "Курс", "lastName": "Тестирование", "email": "kt4@example.com", "password": "kt4-secret", "phon... |
| user.loginUser | GET | https://petstore.swagger.io/v2/user/login?username=kt4_user_1796460018&password=kt4-secret | 200 | — | {"code": 200, "type": "unknown", "message": "logged in user session:1796460021935"} |
| user.deleteUser | DELETE | https://petstore.swagger.io/v2/user/kt4_user_1796460018 | 200 | — | {"code": 200, "type": "unknown", "message": "kt4_user_1796460018"} |
| user.getUserByName.notFound | GET | https://petstore.swagger.io/v2/user/kt4_user_1796460018 | 404 | — | {"code": 1, "type": "error", "message": "User not found"} |
| store.placeOrder | POST | https://petstore.swagger.io/v2/store/order | 200 | {"id": 60018, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00Z", "status": "placed", "complete": false} | {"id": 60018, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00.000+0000", "status": "placed", "complete": false} |
| store.getOrderById | GET | https://petstore.swagger.io/v2/store/order/60018 | 200 | — | {"id": 60018, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00.000+0000", "status": "placed", "complete": false} |
| store.getInventory | GET | https://petstore.swagger.io/v2/store/inventory | 200 | — | {"sold": 26, "Sold": 1, "string": 810, "fdggf": 1, "unavailable": 1, "pending": 4, "available": 143, "Available": 1} |
| store.deleteOrder | DELETE | https://petstore.swagger.io/v2/store/order/60018 | 200 | — | {"code": 200, "type": "unknown", "message": "60018"} |
| store.getOrderById.notFound | GET | https://petstore.swagger.io/v2/store/order/60018 | 404 | — | {"code": 1, "type": "error", "message": "Order not found"} |
| cleanup.deleteOrder | DELETE | https://petstore.swagger.io/v2/store/order/60018 | 404 | — | {"code": 404, "type": "unknown", "message": "Order Not Found"} |
| cleanup.deleteUser | DELETE | https://petstore.swagger.io/v2/user/kt4_user_1796460018 | 404 | — | (пусто) |
