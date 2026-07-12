# API

## `vk_pars.Mixim`

Вспомогательные генераторы случайных полей (без сети).

| Метод | Результат |
|-------|-----------|
| `_getKafedra()` | кафедра из `kafedra` |
| `_getEndname()` | отчество из `endName` |
| `_getDeegree()` | степень из `degree` |
| `_getBookCheck()` | номер зачётки вида `12345678-ДФ` |
| `_getFNAME()` | имя файла `N.pdf` |
| `_getFPasth(name)` | путь `/{id}/{Test\|dock}/{name}.pdf` |
| `_getFullPath()` | `(path, filename)` |
| `_getCom()` | целое `0…2000` |

## `vk_pars.genTable`

Наследует `Mixim`. При создании вызывает `vk_start()`.

### Атрибуты

- `vk_autch` — логин, пароль, `app_id`, версия API
- `vk_api` — клиент `vk.API` после `vk_start()`
- `dicts` — итерируемый набор запросов для поиска

### Методы

#### `_vk_auth_config() -> dict`

Возвращает настройки VK. Значения берутся из переменных окружения `VK_LOGIN`,
`VK_PASSWORD`, `VK_APP_ID`, `VK_API_VERSION`; если переменная не задана, используется
соответствующее значение из `vk_autch`.

#### `vk_start() -> int`

Создаёт `vk.AuthSession` и `vk.API`. Возвращает `0`.

#### `createStudent()`

Генератор кортежей:

```text
(bookcheck, first_name, last_name, endname, kafedra)
```

Имена берутся из VK; остальные поля — из `Mixim`.

#### `createTeachers(coint)`

Генератор кортежей:

```text
(first_name, last_name, endname, kafedra, degree)
```

Параметр `coint` сохранён для совместимости вызовов; фактический объём данных определяется ответом VK (до 400 на каждый символ/токен в `dicts`).

#### Внутренний `__gen(myCount=400)`

Для каждого элемента `dicts` вызывает `users.search`, отбрасывает записи с `last_name` ≤ 5 или `first_name` ≤ 2 символов.

## `drive_p.driveBase`

Наследует `genTable`. В `__init__` поднимает VK-сессию и открывает соединение с PostgreSQL.

### Методы

#### `_db_config() -> dict`

Возвращает параметры подключения к PostgreSQL. Значения берутся из переменных окружения
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`;
если переменная не задана, используется соответствующий атрибут класса `driveBase`.

#### `create()`

`psycopg2.connect(...)` + `set_isolation_level`. Ошибки пишутся в логгер `drive_p:`.

#### `insertDate(strs, arg)`

`cursor.execute(strs, arg)` и `commit`. При `DatabaseError` — warning, без commit.

#### `selectDate(sql_statement)`

`fetchall()` или `None` при ошибке.

#### `__del__()`

Закрывает соединение, если оно было создано.
