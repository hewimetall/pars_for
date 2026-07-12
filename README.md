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
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Для разработки (тесты, покрытие, Ruff):

```bash
pip install -r requirements-dev.txt
```

> Файл `requerest.txt` сохранён для совместимости; актуальный список зависимостей — `requirements.txt`.

## Настройка

### 1. VK

В `vk_pars.py` заполните словарь `genTable.vk_autch`:

```python
vk_autch = {
    "myLogin": "your_login",
    "myPassword": "your_password",
    "myApp_id": "your_app_id",
    "v": "5.103",
}
```

Не коммитьте реальные пароли. Для локальной работы можно подставлять значения через переменные окружения или правки только у себя.

### 2. PostgreSQL

В `drive_p.py` у класса `driveBase` задайте:

| Поле | Назначение |
|------|------------|
| `user` | пользователь БД |
| `passwd` | пароль |
| `database` | имя базы |
| `host` / `port` | хост и порт |

Схема таблиц (`db.stydent`, `db.teachers`, …) должна уже существовать.

## Использование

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

Конфигурация — в `pyproject.toml`.

```bash
ruff check .
ruff format .
pytest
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
