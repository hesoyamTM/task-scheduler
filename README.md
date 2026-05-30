# Task Scheduler

## Описание

Планировщик задач с поддержкой нескольких источников задач. Программа конкурентно
собирает задачи из разных источников и выводит их через CLI. Конкурентность
обеспечивает собственный кооперативный рантайм на генераторах-корутинах,
вынесенный в отдельный пакет `runtime`.

### Сущности

* **Task** — задача с уникальным идентификатором (`UUID`), описанием, приоритетом и произвольным `payload`
* **TaskService** — сервис, который запускает по корутине на каждый источник и сводит все задачи в один канал
* **TaskSource** — протокол источника задач, реализуется адаптерами

### Источники задач (адаптеры)

* **ApiTaskSource** — получает задачи из внешнего HTTP API
* **FileTaskSource** — считывает задачи из локального JSON файла
* **GeneratorTaskSource** — генерирует задачи программно

### Архитектура

```
src/
├── models/         # Доменные модели (Task, дескрипторы-валидаторы, исключения)
├── runtime/        # Кооперативный рантайм: Future, Coroutine, Scheduler, Channel
├── service/        # Бизнес-логика (TaskService, протокол TaskSource)
├── adapters/       # Источники задач (API, File, Generator)
├── controller/     # Слой представления
│   └── cli/        # CLI реализация
└── main.py         # Точка входа
```

Ключевое решение: **логика рантайма не лежит в `service`**. Сервис зависит от
рантайма как от инфраструктуры, но не содержит его. Пакет `runtime`
самодостаточен и ничего не знает о задачах.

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
    ├── models/         # Тесты модели Task и дескрипторов
    ├── runtime/        # Тесты рантайма (scheduler, channel)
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

Проект разрабатывался с использованием чистой архитектуры и паттерна Protocol
для описания интерфейсов.

### Models

Содержит доменные модели. `Task` — основная сущность с полями `id` (UUID),
`description`, `priority`, `status` и `payload`. Валидация полей вынесена в
дескрипторы (`descriptors.py`), доменные ошибки — в `exceptions.py`.

### Runtime

Кооперативный планировщик корутин на генераторах. **Это инфраструктура, а не
бизнес-логика**, поэтому она живёт в отдельном пакете `runtime`, а не в
`service`:

- `Future` (`future.py`) — заглушка для значения, которое станет доступно позже; корутина приостанавливается через `yield from future`
- `Coroutine` (`coroutine.py`) — обёртка над генератором-корутиной, доводит её до завершения шаг за шагом; сама является `Future`, поэтому её можно ожидать
- `Scheduler` (`scheduler.py`) — многопоточный цикл событий; запускает готовые корутины и будит спящие по мере наступления их дедлайнов. Здесь же помощники `sleep`, `entrypoint`, `coroutine`, `run_in_loop` и общий экземпляр `scheduler`
- `Channel` (`channel.py`) — CSP-канал для передачи значений между корутинами; получатель приостанавливается, пока значение не отправят или канал не закроют

Пример использования:

```python
from src.runtime.scheduler import scheduler, sleep

def job(name):
    for i in range(3):
        print(f"{name} {i}")
        yield from sleep(0.05)

scheduler.run_coroutine(job("A"))
scheduler.run_coroutine(job("B"))
scheduler.run()
```

Точку входа удобно оформлять декоратором `entrypoint`:

```python
from src.runtime.scheduler import entrypoint

@entrypoint
def main():
    yield from cli.run()

if __name__ == "__main__":
    main()
```

### Service

Основная бизнес-логика. `TaskService` агрегирует задачи из всех зарегистрированных
источников. Источники добавляются через `add_task_source`, который принимает любой
объект, реализующий протокол `TaskSource`. Метод `get_task_channel` запускает по
корутине на каждый валидный источник, складывает их задачи в общий `Channel` и
закрывает его, когда отработал последний источник.

### Adapters

Реализации протокола `TaskSource`:
- `ApiTaskSource` — делает GET запрос и парсит JSON массив задач
- `FileTaskSource` — читает JSON файл с массивом задач
- `GeneratorTaskSource` — генерирует заданное количество задач

### Controller

Содержит CLI реализацию. `CLI` принимает сервис задач, получает канал через
`get_task_channel()` и печатает каждую задачу по мере её поступления, пока канал
не будет закрыт.

## Инструменты

* [uv](https://github.com/astral-sh/uv) — менеджер зависимостей
* [loguru](https://github.com/Delgan/loguru) — логирование
* [pytest](https://pytest.org) — тестирование
* [pytest-cov](https://pytest-cov.readthedocs.io) — покрытие кода
