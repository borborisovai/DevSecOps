"""Генерация pydantic-моделей из документации API.

Документация Petstore лежит в `docs/petstore-swagger.json`. Из неё берутся
определения схем, и по ним `datamodel-code-generator` собирает модели.
Дальше скрипт сверяет, что сгенерированные модели описывают те же данные,
что и написанные вручную: расхождение означало бы, что тесты проверяют не
тот контракт.

Запуск:  python -m tools.generate_models
Результат: models/generated/petstore_models.py и models/generated/report.md
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SWAGGER_FILE = ROOT / "docs" / "petstore-swagger.json"
GENERATED_DIR = ROOT / "models" / "generated"
GENERATED_FILE = GENERATED_DIR / "petstore_models.py"
REPORT_FILE = GENERATED_DIR / "report.md"


def extract_definitions() -> dict:
    """Достаёт из Swagger-описания определения схем в виде JSON Schema."""
    swagger = json.loads(SWAGGER_FILE.read_text(encoding="utf-8"))
    definitions = swagger.get("definitions", {})
    if not definitions:
        raise SystemExit(f"В {SWAGGER_FILE} нет определений схем")
    return {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "title": "Swagger Petstore",
        "type": "object",
        "definitions": definitions,
    }


def run_generator(schema_file: Path) -> None:
    """Запускает datamodel-code-generator по подготовленной схеме."""
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        "-m",
        "datamodel_code_generator",
        "--input",
        str(schema_file),
        "--input-file-type",
        "jsonschema",
        "--output",
        str(GENERATED_FILE),
        "--output-model-type",
        "pydantic_v2.BaseModel",
        "--class-name",
        "PetstoreDefinitions",
        "--disable-timestamp",
    ]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except FileNotFoundError:
        raise SystemExit(
            "Не установлен datamodel-code-generator. "
            "Поставьте его: pip install datamodel-code-generator"
        )
    except subprocess.CalledProcessError as error:
        raise SystemExit(
            "datamodel-code-generator не справился:\n"
            f"{error.stdout}\n{error.stderr}"
        )


def compare_with_handwritten() -> list[str]:
    """Сравнивает поля сгенерированных и написанных вручную моделей."""
    sys.path.insert(0, str(ROOT))
    from models.order import Order  # noqa: E402
    from models.user import User  # noqa: E402

    generated = GENERATED_FILE.read_text(encoding="utf-8")
    notes: list[str] = []
    for name, model in (("User", User), ("Order", Order)):
        handwritten = sorted(
            field.alias or name_
            for name_, field in model.model_fields.items()
        )
        # имена полей в сгенерированной модели записаны как в спецификации
        present = [field for field in handwritten if f"{field}:" in generated]
        missing = [field for field in handwritten if field not in present]
        if missing:
            notes.append(
                f"- `{name}`: в сгенерированной модели нет полей {missing}"
            )
        else:
            notes.append(
                f"- `{name}`: поля {handwritten} совпадают со спецификацией"
            )
    return notes


def main() -> None:
    schema_file = GENERATED_DIR / "petstore-definitions.schema.json"
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    schema_file.write_text(
        json.dumps(extract_definitions(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Схемы из документации: {schema_file.relative_to(ROOT)}")

    run_generator(schema_file)
    print(f"Модели из документации: {GENERATED_FILE.relative_to(ROOT)}")

    notes = compare_with_handwritten()
    REPORT_FILE.write_text(
        "# Модели, сгенерированные из документации\n\n"
        "Источник: `docs/petstore-swagger.json` (Swagger 2.0, теги `user` и `store`).\n"
        "Генератор: `datamodel-code-generator` (режим `jsonschema`).\n\n"
        "## Сверка с моделями, написанными вручную\n\n"
        + "\n".join(notes)
        + "\n",
        encoding="utf-8",
    )
    print(f"Отчёт о сверке: {REPORT_FILE.relative_to(ROOT)}")
    for note in notes:
        print(f"  {note}")


if __name__ == "__main__":
    main()
