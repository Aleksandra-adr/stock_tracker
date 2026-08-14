# Сервис витрины товаров

REST API для каталога товаров: список с фильтрацией, поиском, сортировкой и пагинацией, карточка товара, список категорий.

## Стек

- Node.js + TypeScript
- Express + CORS (сервис предполагается как API для отдельного фронтенда)
- Zod (валидация query-параметров)
- In-memory хранилище (12 демо-товаров) — слой репозитория (`src/repositories/productRepository.ts`) изолирован, поэтому его легко заменить на реальную БД
- OpenAPI 3.0 (`openapi.yaml`) + Swagger UI на `/docs`
- Vitest + Supertest для тестов

## Запуск

### Локально

```bash
npm install
npm run dev      # разработка (hot-reload)
npm run build && npm start   # production
npm test          # тесты
```

### Docker

```bash
docker compose up --build
```

Сервер стартует на `http://localhost:3000` (порт можно переопределить через `PORT`).
Документация API (Swagger UI): `http://localhost:3000/docs`.

## API

### `GET /api/products`

Список товаров. Query-параметры (все опциональны):

| Параметр   | Тип                                          | Описание                          |
|------------|-----------------------------------------------|------------------------------------|
| category   | string                                         | точное совпадение категории       |
| search     | string                                         | поиск по названию и описанию      |
| minPrice   | number                                         | минимальная цена                  |
| maxPrice   | number                                         | максимальная цена                 |
| inStock    | true/false                                     | наличие на складе                 |
| tags       | string (через запятую, напр. `аудио,новинка`)  | товар должен иметь все теги       |
| sortBy     | price \| rating \| createdAt \| title          | поле сортировки (по умолч. createdAt) |
| sortOrder  | asc \| desc                                    | направление (по умолч. desc)      |
| page       | number                                         | номер страницы (по умолч. 1)      |
| pageSize   | number ≤ 100                                   | размер страницы (по умолч. 10)    |

Ответ:

```json
{
  "items": [ ... ],
  "total": 12,
  "page": 1,
  "pageSize": 10,
  "totalPages": 2
}
```

### `GET /api/products/:id`

Карточка товара. `404`, если не найден.

### `GET /api/products/categories`

Список уникальных категорий: `{ "categories": [...] }`.

### `GET /health`

Проверка живости сервиса.
