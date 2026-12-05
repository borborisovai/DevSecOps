# Журнал запросов КТ 6

Автор, группа: Борисов Александр Иванович ИТ-9.24-3-ДН.
Дата: 2026-12-05 12:13 MSK. Сервис: http://localhost:5000 (учебный пример TodoApi_VSC_Scalar).
Имена задач выбраны заранее: «КТ6-разбор-121337», «КТ6-разбор-121337-patch», «КТ6-разбор-121337-put», «КТ6-разбор-121337-delete».

| Метод | Путь | Тело запроса | Статус | Ответ |
| --- | --- | --- | --- | --- |
| POST | /todoitems | {"name":"КТ6-разбор-121337","isComplete":false} | 201 | {"id":1,"name":"КТ6-разбор-121337","isComplete":false} |
| POST | /todoitems | {"name":"КТ6-разбор-121337","isComplete":false} | 201 | {"id":2,"name":"КТ6-разбор-121337","isComplete":false} |
| POST | /todoitems | {"name":"КТ6-разбор-121337-patch","isComplete":false} | 201 | {"id":3,"name":"КТ6-разбор-121337-patch","isComplete":false} |
| POST | /todoitems | {"name":"КТ6-разбор-121337-put","isComplete":false} | 201 | {"id":4,"name":"КТ6-разбор-121337-put","isComplete":false} |
| POST | /todoitems | {"name":"КТ6-разбор-121337-delete","isComplete":false} | 201 | {"id":5,"name":"КТ6-разбор-121337-delete","isComplete":false} |
| PATCH | /todoitems/3 | {"isComplete":true} | 204 | (пусто) |
| GET | /todoitems/3 | — | 200 | {"id":3,"name":"КТ6-разбор-121337-patch","isComplete":true} |
| PUT | /todoitems/4 | {"isComplete":true} | 204 | (пусто) |
| GET | /todoitems/4 | — | 200 | {"id":4,"name":null,"isComplete":true} |
| DELETE | /todoitems/5 | — | 204 | (пусто) |
| DELETE | /todoitems/5 | — | 404 | (пусто) |
| GET | /todoitems/5 | — | 404 | (пусто) |
| GET | /todoitems/999999 | — | 404 | (пусто) |
| GET | /todoitems | — | 200 | [{"id":1,"name":"КТ6-разбор-121337","isComplete":false},{"id":2,"name":"КТ6-разбор-121337","isComplete":false},{"id":3,"name":"КТ6-разбор-121337-patch","isComplete":true},{"id":4,"name":null,"isComplete":true}] |
| GET | /todoitems/complete | — | 200 | [{"id":3,"name":"КТ6-разбор-121337-patch","isComplete":true},{"id":4,"name":null,"isComplete":true}] |
