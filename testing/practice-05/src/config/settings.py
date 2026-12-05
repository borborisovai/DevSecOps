"""Настройки проекта.

Все настройки собраны в одном объекте: их удобно хранить рядом, а
`BaseSettings` сам читает их из файла `.env` и из переменных окружения —
это то, что нужно для CI/CD.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Корень проекта: на два уровня выше этого файла (config/settings.py).
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Настройки тестового набора."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # --- тестируемый API ------------------------------------------------
    base_url: str = "https://petstore.swagger.io/v2"
    api_key: str = "special-key"
    timeout: float = 10.0

    # Хранит ли сервис созданные объекты. У публичного Petstore состояние
    # общее, поэтому для него проверки «создал -> прочитал» не выполняются.
    petstore_mutable: bool = True

    # --- отчёты ---------------------------------------------------------
    allure_results_dir: str = "reports/allure-results"
    allure_report_file: str = "reports/allure-report.html"

    # --- каталоги -------------------------------------------------------
    schemas_dir: str = "schemas"
    data_dir: str = "data"

    @property
    def project_root(self) -> Path:
        """Каталог проекта."""
        return PROJECT_ROOT

    @property
    def schemas_path(self) -> Path:
        """Каталог с автогенерированными JSON-схемами."""
        return self.project_root / self.schemas_dir

    @property
    def data_path(self) -> Path:
        """Каталог с автогенерированными примерами тестовых данных."""
        return self.project_root / self.data_dir

    @property
    def results_path(self) -> Path:
        """Каталог, куда pytest складывает результаты Allure."""
        return self.project_root / self.allure_results_dir

    @property
    def headers(self) -> dict[str, str]:
        """Заголовки, которые уходят с каждым запросом."""
        return {
            "api_key": self.api_key,
            "accept": "application/json",
        }
