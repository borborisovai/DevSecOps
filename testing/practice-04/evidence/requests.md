| Операция | Метод | Адрес | Код | Тело запроса | Ключевое в ответе |
| --- | --- | --- | --- | --- | --- |
| user.createUser | POST | https://petstore.swagger.io/v2/user | 200 | {"id": 60028, "username": "kt4_user_1796460028", "firstName": "Курс", "lastName": "Тестирование", "email": "kt4@example.com", "password": "kt4-secret", "phone": "+7-000-000-00-00", "userStatus": 1} | {"code": 200, "type": "unknown", "message": "60028"} |
| user.getUserByName | GET | https://petstore.swagger.io/v2/user/kt4_user_1796460028 | 200 | — | {"id": 60028, "username": "kt4_user_1796460028", "firstName": "Курс", "lastName": "Тестирование", "email": "kt4@example.com", "password": "kt4-secret", "phon... |
| user.loginUser | GET | https://petstore.swagger.io/v2/user/login?username=kt4_user_1796460028&password=kt4-secret | 200 | — | {"code": 200, "type": "unknown", "message": "logged in user session:1796460031332"} |
| user.deleteUser | DELETE | https://petstore.swagger.io/v2/user/kt4_user_1796460028 | 200 | — | {"code": 200, "type": "unknown", "message": "kt4_user_1796460028"} |
| user.getUserByName.notFound | GET | https://petstore.swagger.io/v2/user/kt4_user_1796460028 | 404 | — | {"code": 1, "type": "error", "message": "User not found"} |
| store.placeOrder | POST | https://petstore.swagger.io/v2/store/order | 200 | {"id": 60028, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00Z", "status": "placed", "complete": false} | {"id": 60028, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00.000+0000", "status": "placed", "complete": false} |
| store.getOrderById | GET | https://petstore.swagger.io/v2/store/order/60028 | 200 | — | {"id": 60028, "petId": 1, "quantity": 3, "shipDate": "2024-01-01T00:00:00.000+0000", "status": "placed", "complete": false} |
| store.getInventory | GET | https://petstore.swagger.io/v2/store/inventory | 200 | — | {"sold": 26, "Sold": 1, "string": 811, "fdggf": 1, "unavailable": 1, "pending": 4, "available": 142, "Available": 1} |
| store.deleteOrder | DELETE | https://petstore.swagger.io/v2/store/order/60028 | 200 | — | {"code": 200, "type": "unknown", "message": "60028"} |
| store.getOrderById.notFound | GET | https://petstore.swagger.io/v2/store/order/60028 | 404 | — | {"code": 1, "type": "error", "message": "Order not found"} |
| cleanup.deleteOrder | DELETE | https://petstore.swagger.io/v2/store/order/60028 | 404 | — | {"code": 404, "type": "unknown", "message": "Order Not Found"} |
| cleanup.deleteUser | DELETE | https://petstore.swagger.io/v2/user/kt4_user_1796460028 | 404 | — | (пусто) |
