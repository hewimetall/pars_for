# pars_for

Генерация тестовых ФИО через **VK API** и загрузка строк в **PostgreSQL**.

## Возможности

- `vk_pars.genTable` — поиск пользователей VK и сборка записей студентов / преподавателей
- `drive_p.driveBase` — подключение к PostgreSQL и `INSERT` / `SELECT`

## Требования

- Python 3.10+
- PostgreSQL
- VK-приложение (Standalone) и учётные данные для `vk.AuthSession`

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Для разработки (тесты, покрытие, Ruff):

```bash
python -m pip install -r requirements-dev.txt
```

> Файл `requerest.txt` сохранён для совместимости; актуальный список зависимостей — `requirements.txt`.

## Настройка

### 1. VK

Рекомендуемый способ — переменные окружения:

| Переменная | Назначение | Значение по умолчанию |
|------------|------------|-----------------------|
| `VK_LOGIN` | логин пользователя VK | `genTable.vk_autch["myLogin"]` |
| `VK_PASSWORD` | пароль пользователя VK | `genTable.vk_autch["myPassword"]` |
| `VK_APP_ID` | ID Standalone-приложения VK | `genTable.vk_autch["myApp_id"]` |
| `VK_API_VERSION` | версия VK API | `5.103` |

```bash
export VK_LOGIN="your_login"
export VK_PASSWORD="your_password"
export VK_APP_ID="your_app_id"
export VK_API_VERSION="5.103"
```

Для старого сценария можно переопределить словарь `genTable.vk_autch`:

```python
vk_autch = {
    "myLogin": "your_login",
    "myPassword": "your_password",
    "myApp_id": "your_app_id",
    "v": "5.103",
}
```

Не коммитьте реальные пароли. Для локальной работы храните секреты в окружении или в неотслеживаемом `.env`.

### 2. PostgreSQL

Рекомендуемый способ — переменные окружения:

| Переменная | Назначение | Значение по умолчанию |
|------------|------------|-----------------------|
| `POSTGRES_USER` | пользователь БД | `python_worker` |
| `POSTGRES_PASSWORD` | пароль | `123123123` |
| `POSTGRES_DB` | имя базы | `test_work` |
| `POSTGRES_HOST` | хост | `127.0.0.1` |
| `POSTGRES_PORT` | порт | `5432` |

```bash
export POSTGRES_USER="python_worker"
export POSTGRES_PASSWORD="change_me"
export POSTGRES_DB="test_work"
export POSTGRES_HOST="127.0.0.1"
export POSTGRES_PORT="5432"
```

Для совместимости значения также можно переопределять атрибутами класса `driveBase`
(`user`, `passwd`, `database`, `host`, `port`).

Схема таблиц (`db.stydent`, `db.teachers`, …) должна уже существовать.

## Использование

После установки зависимостей и настройки окружения:

```bash
python drive_p.py
```

Типичный сценарий в коде:

```python
from drive_p import driveBase

db = driveBase()

for row in db.createStudent():
    db.insertDate(
        """INSERT INTO db.stydent (
             bookcheck, firstname, secondname, endname, kafedra
           ) VALUES (%s,%s,%s,%s,%s);""",
        row,
    )

for row in db.createTeachers(650):
    db.insertDate(
        """INSERT INTO db.teachers (
             firstname, secondname, endname, kafedra, degree
           ) VALUES (%s,%s,%s,%s,%s);""",
        row,
    )
```

Параметр конструктора `genTable(dicts=...)` — строка/итерируемый набор запросов для `users.search(q=...)`. По умолчанию: `"фапрсдл"`.

## Документация API

Подробное описание классов и методов: [docs/api.md](docs/api.md).

## Качество кода

| Инструмент | Команда | Порог |
|------------|---------|--------|
| Ruff (lint) | `ruff check .` | без ошибок |
| Ruff (format) | `ruff format --check .` | отформатировано |
| Pytest + coverage | `pytest` | **≥ 93%** |
| Dependency audit | `pip-audit -r requirements.txt` | без известных уязвимостей |

Конфигурация — в `pyproject.toml`.

```bash
ruff check .
ruff format .
pytest
pip-audit -r requirements.txt
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) на каждый push/PR в `master`/`main`:

1. установка зависимостей
2. `ruff check` + `ruff format --check`
3. `pytest` с `--cov-fail-under=93`

## Структура

```
.
├── vk_pars.py              # Mixim + genTable (VK)
├── drive_p.py              # driveBase (PostgreSQL)
├── requirements.txt        # runtime
├── requirements-dev.txt    # pytest, coverage, ruff
├── pyproject.toml          # ruff / pytest / coverage
├── docs/api.md
├── tests/
└── .github/workflows/ci.yml
```

## Лицензия

См. [LICENSE](LICENSE).
