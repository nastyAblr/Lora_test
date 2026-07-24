# Lora Test — языковое тестирование (Django)

Веб-приложение для проверки уровня владения языком (французский, английский, русский): скрининг, углублённые тесты по CEFR (A1–C2), тематические блоки и кастомный редактор вопросов.

**Demo:** https://lora-test.onrender.com  
**Репозиторий:** https://github.com/nastyAblr/Lora_test

---

## Возможности

- Выбор языка теста (FR / EN / RU)
- Общий скрининг (в т.ч. французский core — 30 вопросов)
- Углублённые тесты по уровням CEFR A1–C2 (по 60 вопросов)
- Тематический тест (passé composé, A1)
- Подсчёт результатов, сохранение прохождения, страница результата
- Кастомный редактор вопросов и ответов (`/editor/questions/`)
- Деплой на Render (Gunicorn + WhiteNoise; PostgreSQL через `DATABASE_URL`)

---

## Стек

| Слой | Технологии |
|------|------------|
| Backend | Python 3.12, Django 6 |
| БД | SQLite (локально) / PostgreSQL (production) |
| Конфиг | `python-decouple`, переменные окружения |
| Статика | WhiteNoise |
| Деплой | Render, Gunicorn |

---

## Быстрый старт (локально)

```bash
git clone https://github.com/nastyAblr/Lora_test.git
cd Lora_test

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Создай файл `.env` рядом с `manage.py` (можно скопировать из `.env.example`):

```env
SECRET_KEY=сгенерируй-свой-секретный-ключ
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

```bash
python manage.py migrate
python manage.py runserver
```

Открой http://127.0.0.1:8000/

---

## Структура проекта

```
Lora_test/                 # корень репозитория
├── manage.py
├── requirements.txt
├── render.yaml            # Blueprint для Render
├── build.sh
├── .env.example
├── tester/                # настройки Django-проекта
└── career_test/           # основное приложение (views, models, templates, data)
```

---

## Переменные окружения

| Переменная | Назначение |
|------------|------------|
| `SECRET_KEY` | Секрет Django (**обязателен**) |
| `DEBUG` | `True` локально, `False` на проде |
| `ALLOWED_HOSTS` | Хосты приложения |
| `DATABASE_URL` | PostgreSQL на проде (опционально локально) |
| `DATABASE_SSL_REQUIRE` | `true` для облачных Postgres |

Секреты не хранятся в git. Файл `.env` в `.gitignore`; шаблон — `.env.example`.

---

## Деплой (Render)

- Runtime: Python (см. `runtime.txt` / `PYTHON_VERSION`)
- Build: `build.sh` (зависимости, `collectstatic`, `migrate`)
- Start: `gunicorn tester.wsgi:application`
- В панели Render задаются `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, при необходимости `DATABASE_URL`

---

## Что можно рассказать на собеседовании

- Модели вопросов/ответов с мультиязычными полями и наборами тестов (suite)
- Сессии прохождения и расчёт результата
- Отдельный UI-редактор контента без полной зависимости от Django Admin
- Подготовка к production: env-конфиг, WhiteNoise, Gunicorn, Render Blueprint

---

## Лицензия

Учебный / портфолио-проект.
