# Document Storage Service

Cервис для хранения документов с версионированием, метаданными и базовым AI-анализом.

## Функциональность

-  Загрузка файлов (PDF, DOCX, PNG)
-  Автоматическое версионирование файлов
-  Хранение метаданных в базе данных
-  Получение списка всех файлов
-  AI-анализ документов (mock-реализация/использование openai)
-  Получение результатов анализа

## Технологии

- **Python 3.11+**
- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **SQLite** - база данных (можно легко заменить на PostgreSQL)
- **Docker** - контейнеризация

## Установка и запуск

### Локальный запуск

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите приложение:
```bash
uvicorn main:app --reload
```

Приложение будет доступно по адресу: http://localhost:8000

### Запуск с Docker

1. Соберите и запустите контейнер:
```bash
docker-compose up --build
```

2. Приложение будет доступно по адресу: http://localhost:8000

## API Endpoints

### 1. Загрузка файла

**POST** `/files/upload`

Загружает файл и автоматически создает версию.

**Запрос:**
- Формат: `multipart/form-data`
- Поле: `file` (файл для загрузки)

**Ответ:**
```json
{
  "id": 1,
  "original_name": "plan.pdf",
  "version": 1,
  "path": "./storage/plan_v1.pdf",
  "file_size": 20000,
  "file_type": "pdf",
  "uploaded_at": "2025-12-10T12:00:00",
  "uploaded_by": 1
}
```

**Пример с curl:**
```bash
curl -X POST "http://localhost:8000/files/upload" \
  -F "file=@plan.pdf"
```

**Важно:** 
- Имя поля в форме должно быть `file` (совпадает с именем параметра)
- Content-Type должен быть `multipart/form-data`
- При использовании Postman/Swagger UI убедитесь, что выбрана опция "form-data" и поле называется `file`

### 2. Получение списка файлов

**GET** `/files`

Возвращает список всех загруженных файлов.

**Ответ:**
```json
[
  {
    "id": 1,
    "original_name": "plan.pdf",
    "version": 3,
    "uploaded_at": "2025-12-10T12:00:00",
    "file_size": 20000
  }
]
```

### 3. Запуск анализа файла

**POST** `/files/{file_id}/analyze`

Запускает AI-анализ указанного файла.

**Ответ:**
```json
{
  "id": 1,
  "file_id": 1,
  "analysis_text": "Файл относительно небольшой (19.53 КБ). Тип файла: PDF. Версия: 3. Файл имеет несколько версий, изменения выглядят умеренными.",
  "created_at": "2025-12-10T12:05:00"
}
```

### 4. Получение результата анализа

**GET** `/files/{file_id}/analysis`

Возвращает последний результат анализа для файла.

**Ответ:**
```json
{
  "id": 1,
  "file_id": 1,
  "analysis_text": "Файл относительно небольшой (19.53 КБ). Тип файла: PDF. Версия: 3. Файл имеет несколько версий, изменения выглядят умеренными.",
  "created_at": "2025-12-10T12:05:00"
}
```

## Версионирование

При загрузке файла с тем же именем автоматически создается новая версия:
- Первая загрузка `plan.pdf` → версия 1 → `plan_v1.pdf`
- Вторая загрузка `plan.pdf` → версия 2 → `plan_v2.pdf`
- Третья загрузка `plan.pdf` → версия 3 → `plan_v3.pdf`

Старые версии сохраняются на диске и в базе данных.

## Структура проекта

```
fastApiProject/
├── main.py              # Основной файл приложения с API endpoints
├── database.py          # Настройка базы данных
├── models.py            # Модели SQLAlchemy (File, Analysis)
├── schemas.py           # Pydantic схемы для валидации
├── services.py          # Бизнес-логика (сохранение файлов, анализ)
├── requirements.txt     # Зависимости проекта
├── Dockerfile           # Docker образ
├── docker-compose.yml   # Docker Compose конфигурация
├── README.md            # Документация
└── storage/             # Директория для хранения файлов (создается автоматически)
```

## База данных

Используется SQLite по умолчанию. Для использования PostgreSQL:

1. Измените `DATABASE_URL` в `database.py` или через переменную окружения:
```python
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/dbname"
```

2. Установите драйвер PostgreSQL:
```bash
pip install psycopg2-binary
```

## AI-анализ

В текущей реализации используется mock-функция для анализа файлов. Для интеграции с реальным OpenAI API:

1. Установите библиотеку:
```bash
pip install openai
```

2. Замените функцию `analyze_file_mock` в `services.py` на реальный вызов API.

## Документация API

После запуска приложения доступна интерактивная документация:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc


# FastAPI
