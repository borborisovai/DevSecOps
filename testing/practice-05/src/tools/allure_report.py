"""Сборка читаемого HTML-отчёта из результатов Allure.

`allure-pytest` складывает результаты в каталог `allure-results` в виде
JSON-файлов. Обычно из них делают отчёт командой `allure generate`, но ей
нужна Java. Здесь отчёт собирается напрямую из тех же JSON: он
самодостаточный, открывается в браузере и не требует ничего, кроме Python.

Запуск:  python -m tools.allure_report [каталог_результатов] [файл_отчёта]
"""

import json
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RESULTS = ROOT / "reports" / "allure-results"
DEFAULT_REPORT = ROOT / "reports" / "allure-report.html"
SUMMARY_FILE = ROOT / "reports" / "allure-summary.json"

STATUS_ICON = {
    "passed": "&#10003;",
    "failed": "&#10007;",
    "broken": "!",
    "skipped": "&#8211;",
    "unknown": "?",
}


def load_results(results_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Читает результаты тестов и контейнеры (фикстуры) из каталога.

    В каталоге могут лежать результаты прошлых прогонов, поэтому для
    каждого теста берётся самая свежая запись.
    """
    freshest: dict[str, dict[str, Any]] = {}
    containers: list[dict[str, Any]] = []
    for path in sorted(results_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if "fullName" in payload:
            key = str(payload.get("fullName"))
            previous = freshest.get(key)
            if previous is None or payload.get("start", 0) >= previous.get("start", 0):
                freshest[key] = payload
        elif "befores" in payload or "afters" in payload:
            containers.append(payload)
    tests = sorted(freshest.values(), key=lambda item: str(item.get("fullName")))
    return tests, containers


def label_value(payload: dict[str, Any], name: str) -> str:
    """Достаёт значение метки (severity, tag, owner и т. п.)."""
    for label in payload.get("labels", []):
        if label.get("name") == name:
            return str(label.get("value", ""))
    return ""


def label_values(payload: dict[str, Any], name: str) -> list[str]:
    """Достаёт все значения метки с данным именем."""
    return [
        str(label.get("value", ""))
        for label in payload.get("labels", [])
        if label.get("name") == name
    ]


def humanize(seconds: float) -> str:
    """Человекочитаемая длительность."""
    if seconds < 1:
        return f"{seconds * 1000:.0f} мс"
    return f"{seconds:.2f} с"


def attachment_body(results_dir: Path, attachment: dict[str, Any]) -> str:
    """Читает содержимое вложения по его файлу."""
    source = attachment.get("source")
    if not source:
        return ""
    path = results_dir / source
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def render_steps(
    steps: list[dict[str, Any]],
    results_dir: Path,
    depth: int = 0,
) -> str:
    """Рисует дерево шагов теста с вложениями."""
    if not steps:
        return ""
    parts = ['<ol class="steps">']
    for step in steps:
        status = step.get("status", "unknown")
        icon = STATUS_ICON.get(status, "?")
        parts.append(
            f'<li class="step {escape(str(status))}">'
            f'<span class="step-name"><span class="icon">{icon}</span>'
            f'{escape(str(step.get("name", "")))}</span>'
        )
        details = step.get("parameters") or []
        if details:
            items = "".join(
                f"<li><code>{escape(str(item.get('name')))}</code> = "
                f"{escape(str(item.get('value')))}</li>"
                for item in details
            )
            parts.append(f'<ul class="params">{items}</ul>')
        attachments = step.get("attachments") or []
        if attachments:
            blocks = []
            for attachment in attachments:
                body = attachment_body(results_dir, attachment)
                blocks.append(
                    f'<div class="attachment"><div class="attachment-name">'
                    f"{escape(str(attachment.get('name', 'вложение')))}</div>"
                    f'<pre>{escape(body)}</pre></div>'
                )
            parts.append("".join(blocks))
        nested = render_steps(step.get("steps") or [], results_dir, depth + 1)
        if nested:
            parts.append(nested)
        parts.append("</li>")
    parts.append("</ol>")
    return "".join(parts)


def render_test(
    payload: dict[str, Any],
    results_dir: Path,
    containers_by_name: dict[str, list[dict[str, Any]]],
) -> str:
    """Рисует карточку одного теста."""
    status = payload.get("status", "unknown")
    icon = STATUS_ICON.get(status, "?")
    name = payload.get("name", "")
    full_name = payload.get("fullName", "")
    start = payload.get("start", 0) / 1000
    stop = payload.get("stop", 0) / 1000
    duration = max(stop - start, 0.0)

    tags = label_values(payload, "tag")
    severity = label_value(payload, "severity")
    owner = label_value(payload, "owner")
    links = payload.get("links") or []

    parts = [
        f'<article class="test {escape(str(status))}">',
        '<header class="test-head">',
        f'<span class="badge {escape(str(status))}">{icon}</span>',
        f'<h3>{escape(str(name))}</h3>',
        f'<span class="duration">{humanize(duration)}</span>',
        "</header>",
        f'<p class="full-name">{escape(str(full_name))}</p>',
    ]

    meta = []
    if severity:
        meta.append(f"severity: {severity}")
    if owner:
        meta.append(f"owner: {owner}")
    if tags:
        meta.append("теги: " + ", ".join(tags))
    if meta:
        parts.append(f'<p class="meta">{" · ".join(escape(m) for m in meta)}</p>')

    if links:
        items = "".join(
            f'<li><a href="{escape(str(link.get("url", "")))}">'
            f'{escape(str(link.get("name") or link.get("url")))}</a></li>'
            for link in links
        )
        parts.append(f'<ul class="links">{items}</ul>')

    details = payload.get("statusDetails") or {}
    if details.get("message"):
        parts.append(
            f'<pre class="failure">{escape(str(details["message"]))}</pre>'
        )

    setup_steps = []
    for container in containers_by_name.get(payload.get("name", ""), []):
        setup_steps.extend(container.get("befores") or [])
    if setup_steps:
        parts.append('<h4>Подготовка (фикстуры)</h4>')
        parts.append(render_steps(setup_steps, results_dir))

    parts.append("<h4>Шаги теста</h4>")
    parts.append(render_steps(payload.get("steps") or [], results_dir))

    teardown_steps = []
    for container in containers_by_name.get(payload.get("name", ""), []):
        teardown_steps.extend(container.get("afters") or [])
    if teardown_steps:
        parts.append("<h4>Завершение (фикстуры)</h4>")
        parts.append(render_steps(teardown_steps, results_dir))

    parts.append("</article>")
    return "".join(parts)


def build_report(results_dir: Path, report_file: Path) -> dict[str, Any]:
    """Собирает HTML-отчёт и сводку по результатам."""
    tests, containers = load_results(results_dir)
    containers_by_name: dict[str, list[dict[str, Any]]] = {}
    for container in containers:
        containers_by_name.setdefault(container.get("name", ""), []).append(container)

    counts = {"total": len(tests), "passed": 0, "failed": 0, "broken": 0, "skipped": 0}
    for test in tests:
        status = str(test.get("status", "unknown"))
        if status in counts:
            counts[status] += 1

    cards = "".join(render_test(test, results_dir, containers_by_name) for test in tests)
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Отчёт Allure — тесты API Petstore</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 24px;
         background: #f6f7f9; color: #1b1f23; }}
  h1 {{ margin: 0 0 4px; font-size: 22px; }}
  h3 {{ margin: 0; font-size: 16px; }}
  h4 {{ margin: 18px 0 8px; font-size: 13px; text-transform: uppercase;
        letter-spacing: .04em; color: #6b7280; }}
  .summary {{ display: flex; gap: 10px; flex-wrap: wrap; margin: 18px 0 24px; }}
  .tile {{ background: #fff; border: 1px solid #e3e6ea; border-radius: 10px;
           padding: 12px 18px; min-width: 110px; }}
  .tile b {{ display: block; font-size: 22px; }}
  .tile span {{ color: #6b7280; font-size: 12px; }}
  .tile.passed b {{ color: #1a7f37; }} .tile.failed b {{ color: #cf222e; }}
  .tile.broken b {{ color: #9a6700; }} .tile.skipped b {{ color: #6b7280; }}
  .test {{ background: #fff; border: 1px solid #e3e6ea; border-left: 4px solid #d0d7de;
          border-radius: 10px; padding: 14px 18px; margin-bottom: 14px; }}
  .test.passed {{ border-left-color: #1a7f37; }} .test.failed {{ border-left-color: #cf222e; }}
  .test.broken {{ border-left-color: #9a6700; }} .test.skipped {{ border-left-color: #6b7280; }}
  .test-head {{ display: flex; align-items: center; gap: 10px; }}
  .duration {{ margin-left: auto; color: #6b7280; font-size: 12px; }}
  .badge {{ width: 22px; height: 22px; border-radius: 50%; color: #fff; font-size: 12px;
           display: inline-flex; align-items: center; justify-content: center; }}
  .badge.passed {{ background: #1a7f37; }} .badge.failed {{ background: #cf222e; }}
  .badge.broken {{ background: #9a6700; }} .badge.skipped {{ background: #6b7280; }}
  .full-name {{ margin: 6px 0; font-family: ui-monospace, Menlo, monospace;
               font-size: 12px; color: #6b7280; }}
  .meta {{ margin: 0 0 8px; font-size: 12px; color: #6b7280; }}
  .links {{ margin: 6px 0; padding-left: 18px; font-size: 13px; }}
  .steps {{ margin: 6px 0 0; padding-left: 20px; }}
  .steps li {{ margin: 4px 0; }}
  .icon {{ display: inline-block; width: 18px; color: #1a7f37; font-weight: 700; }}
  .step.failed .icon {{ color: #cf222e; }} .step.broken .icon {{ color: #9a6700; }}
  .step-name {{ font-size: 13px; }}
  .params {{ margin: 2px 0 2px 18px; font-size: 12px; color: #57606a; }}
  .attachment {{ margin: 6px 0 6px 18px; }}
  .attachment-name {{ font-size: 12px; color: #6b7280; margin-bottom: 2px; }}
  pre {{ background: #f6f8fa; border: 1px solid #eaecef; border-radius: 6px;
        padding: 10px; overflow-x: auto; font-size: 12px; margin: 0;
        font-family: ui-monospace, Menlo, monospace; }}
  .failure {{ border-color: #ff8182; background: #fff8f8; }}
  .footer {{ color: #6b7280; font-size: 12px; margin-top: 20px; }}
</style>
</head>
<body>
<h1>Отчёт Allure — тесты API Petstore</h1>
<p class="meta">Собран {generated} из результатов pytest в формате Allure.</p>
<div class="summary">
  <div class="tile"><b>{counts['total']}</b><span>всего тестов</span></div>
  <div class="tile passed"><b>{counts['passed']}</b><span>успешно</span></div>
  <div class="tile failed"><b>{counts['failed']}</b><span>упало</span></div>
  <div class="tile broken"><b>{counts['broken']}</b><span>ошибок</span></div>
  <div class="tile skipped"><b>{counts['skipped']}</b><span>пропущено</span></div>
</div>
{cards}
<p class="footer">Исходные результаты Allure: <code>{escape(str(results_dir))}</code></p>
</body>
</html>
"""

    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_text(html, encoding="utf-8")

    summary = {
        "generated_at": generated,
        "results_dir": str(results_dir),
        "report_file": str(report_file),
        **counts,
        "tests": [
            {
                "name": test.get("name"),
                "full_name": test.get("fullName"),
                "status": test.get("status"),
                "duration_ms": int(test.get("stop", 0) - test.get("start", 0)),
                "tags": label_values(test, "tag"),
                "severity": label_value(test, "severity"),
                "links": [link.get("url") for link in (test.get("links") or [])],
            }
            for test in tests
        ],
    }
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_FILE.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return summary


def main(argv: list[str]) -> int:
    results_dir = Path(argv[0]) if argv else DEFAULT_RESULTS
    report_file = Path(argv[1]) if len(argv) > 1 else DEFAULT_REPORT
    if not results_dir.is_dir():
        print(f"Каталог результатов не найден: {results_dir}", file=sys.stderr)
        return 1
    summary = build_report(results_dir, report_file)
    print(
        f"Отчёт: {report_file} "
        f"(всего {summary['total']}, успешно {summary['passed']}, "
        f"упало {summary['failed']}, ошибок {summary['broken']}, "
        f"пропущено {summary['skipped']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
