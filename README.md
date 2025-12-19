# FastAPI Microservices Project

Два микросервиса на FastAPI: TODO-сервис и сервис сокращения URL.

## Структура проекта

```
├── todo_app/           # TODO-сервис
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
├── shorturl_app/       # Сервис сокращения URL
│   ├── main.py
│   ├── requirements.txt
│   └── Dockerfile
└── README.md
```

## TODO-сервис

CRUD-операции для списка задач с хранением в SQLite.

### Эндпоинты:
- `POST /items` — создание задачи
- `GET /items` — получение всех задач
- `GET /items/{item_id}` — получение задачи по ID
- `PUT /items/{item_id}` — обновление задачи
- `DELETE /items/{item_id}` — удаление задачи

## Сервис сокращения URL

Создание коротких ссылок для длинных URL.

### Эндпоинты:
- `POST /shorten` — создание короткой ссылки
- `GET /{short_id}` — редирект на полный URL
- `GET /stats/{short_id}` — информация о ссылке

## Локальный запуск (без Docker)

### TODO-сервис:
```bash
cd todo_app
pip install -r requirements.txt
DATA_DIR=./data uvicorn main:app --reload --port 8000
```

### Сервис сокращения URL:
```bash
cd shorturl_app
pip install -r requirements.txt
DATA_DIR=./data uvicorn main:app --reload --port 8001
```

## Запуск через Docker

### 1. Создание именованных томов:
```bash
docker volume create todo_data
docker volume create shorturl_data
```

### 2. Сборка образов:
```bash
docker build -t pbondarev/todo-service:latest todo_app/
docker build -t pbondarev/shorturl-service:latest shorturl_app/
```

### 3. Запуск контейнеров:
```bash
docker run -d -p 8000:80 -v todo_data:/app/data pbondarev/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data pbondarev/shorturl-service:latest
```

### 4. Проверка:
- TODO-сервис: http://localhost:8000/docs
- Short URL сервис: http://localhost:8001/docs

## Docker Hub

Образы доступны на Docker Hub:
- `pbondarev/todo-service:latest`
- `pbondarev/shorturl-service:latest`

### Запуск из Docker Hub:
```bash
docker run -d -p 8000:80 -v todo_data:/app/data pbondarev/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data pbondarev/shorturl-service:latest
```

## Примеры использования

### TODO-сервис:

Создание задачи:
```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Купить молоко", "description": "В магазине у дома"}'
```

Получение всех задач:
```bash
curl http://localhost:8000/items
```

### Сервис сокращения URL:

Создание короткой ссылки:
```bash
curl -X POST http://localhost:8001/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.example.com/very/long/url"}'
```

Получение статистики:
```bash
curl http://localhost:8001/stats/{short_id}
```

## Автор

Пётр Бондарев
GitHub: petrobond
DockerHub: pbondarev
Telegram: Petr_Bond
