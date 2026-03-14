# Task Scheduler

## Описание

Планировщик задач с поддержкой нескольких источников задач. Программа собирает задачи из разных источников и выводит их через CLI.

### Сущности

* **Task** — задача, содержащая уникальный идентификатор (`UUID`) и произвольные данные (`payload`)
* **TaskService** — сервис для управления задачами, агрегирует задачи из всех зарегистрированных источников
* **TaskSource** — протокол источника задач, реализуется адаптерами

### Источники задач (адаптеры)

* **ApiTaskSource** — получает задачи из внешнего HTTP API
* **FileTaskSource** — считывает задачи из локального JSON файла
* **GenetatorTaskSource** — генерирует задачи программно

### Архитектура

```
src/
├── models/         # Доменные модели (Task)
├── service/        # Бизнес-логика (TaskService, интерфейс TaskSource)
├── adapters/       # Источники задач (API, File, Generator)
├── controller/     # Слой представления
│   └── cli/        # CLI реализация
└── main.py         # Точка входа
```

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

или

```bash
uv sync
```

## Запуск

```bash
python3 -m src.main
```

или

```bash
make run
```

## Тестирование

```bash
uv run pytest --cov=src
```

или

```bash
make test
```

### Структура тестов

```
tests/
└── units/
    ├── models/         # Тесты модели Task
    ├── service/        # Тесты TaskService
    ├── adapters/       # Тесты адаптеров (api, file, generator)
    └── controller/
        └── cli/        # Тесты CLI
```

### Проверка покрытия

```bash
# Краткий отчёт в терминале
pytest --cov=src --cov-report=term-missing

# HTML отчёт
pytest --cov=src --cov-report=html
```

## Разработка

Проект разрабатывался с использованием чистой архитектуры и паттерна Protocol для описания интерфейсов.

### Models

Содержит доменные модели. `Task` — основная сущность с полями `id` (UUID) и `payload` (dict).

### Service

Основная бизнес-логика. `TaskService` агрегирует задачи из всех зарегистрированных источников.
Источники добавляются через метод `add_task_source`, который принимает любой объект, реализующий протокол `TaskSource`.

### Adapters

Реализации протокола `TaskSource`:
- `ApiTaskSource` — делает GET запрос и парсит JSON массив задач
- `FileTaskSource` — читает JSON файл с массивом задач
- `GenetatorTaskSource` — генерирует заданное количество задач с фиксированным payload

### Controller

Содержит CLI реализацию. `CLI` принимает `TaskService`, вызывает `get_tasks()` и печатает каждую задачу.

## Инструменты

* [uv](https://github.com/astral-sh/uv) — менеджер зависимостей
* [loguru](https://github.com/Delgan/loguru) — логирование
* [pytest](https://pytest.org) — тестирование
* [pytest-cov](https://pytest-cov.readthedocs.io) — покрытие кода
