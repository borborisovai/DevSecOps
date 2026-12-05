"""Генерация JSON-схем и примеров тестовых данных из моделей pydantic.

Схемы вручную не пишутся: они снимаются с моделей, поэтому расходятся с
ними только по одной причине — если забыли перегенерировать.

Запуск:  python -m tools.generate_schemas
Результат: schemas/*.schema.json и data/*.sample.json
"""

import json
from pathlib import Path

from models.order import Inventory, NewOrder, Order
from models.user import LoginToken, NewUser, User

# Схемы ответов, которые проверяются в тестах.
RESPONSE_MODELS = {
    "user": User,
    "order": Order,
    "inventory": Inventory,
    "login_token": LoginToken,
}

# Модели, из которых получаются примеры тестовых данных.
REQUEST_MODELS = {
    "new_user": NewUser,
    "new_order": NewOrder,
}


def write_json(path: Path, payload: object) -> None:
    """Пишет JSON в файл."""
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    schemas_dir = root / "schemas"
    data_dir = root / "data"
    schemas_dir.mkdir(exist_ok=True)
    data_dir.mkdir(exist_ok=True)

    print("JSON-схемы ответов:")
    for name, model in RESPONSE_MODELS.items():
        path = schemas_dir / f"{name}.schema.json"
        write_json(path, model.model_json_schema())
        print(f"  {name:<12} -> {path.relative_to(root)}")

    print("Примеры тестовых данных:")
    for name, model in REQUEST_MODELS.items():
        path = data_dir / f"{name}.sample.json"
        write_json(path, model().model_dump(by_alias=True, mode="json"))
        print(f"  {name:<12} -> {path.relative_to(root)}")


if __name__ == "__main__":
    main()
