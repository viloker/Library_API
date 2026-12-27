# Library API

Library Service — an online management system for book borrowings, built with Django REST Framework.
It replaces paper-based tracking of books, borrowings, users and payments with a REST API
that is fully usable through the browsable API and Swagger UI.

## Current status

| Part | Status |
|------|--------|
| Users service (custom user with email login, registration, JWT, profile) | Done |
| Books service (CRUD with admin-only permissions) | Done |
| Borrowings service: model, list and detail endpoints | Done |
| Borrowings service: create a borrowing | Done |
| Borrowings service: filtering and access restrictions | Done |
| Borrowings service: return a borrowing | Done |
| Payments (list and detail) | Planned |
| Telegram notifications, scheduled overdue check, Stripe payments, docker-compose | Not implemented |

This README is extended with every finished task.

## Tech stack

- Python 3.13
- Django 6.1
- Django REST Framework
- Simple JWT (JWT authentication)
- drf-spectacular (Swagger / OpenAPI documentation)
- python-dotenv (environment variables)
- SQLite (default database)
- black, flake8 (code style), coverage (test coverage)

## Getting started

1. Clone the repository and go to the project folder:

   ```bash
   git clone <repository-url>
   cd Library_API
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create the `.env` file from the sample and fill in your values:

   ```bash
   cp .env.sample .env
   ```

   | Variable | Description |
   |----------|-------------|
   | `SECRET_KEY` | Django secret key |
   | `DEBUG` | `True` for development, anything else disables debug |

   The `.env` file is ignored by git and must never be committed.

5. Apply migrations and run the server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. (Optional) Create an administrator:

   ```bash
   python manage.py createsuperuser
   ```

The API is now available at `http://127.0.0.1:8000/`.

## API documentation

Interactive Swagger UI: `http://127.0.0.1:8000/api/docs/`

OpenAPI schema: `http://127.0.0.1:8000/api/schema/`

## Authentication

The project uses a custom `User` model: the **email** is the login (there is no username).

Authentication is done with JWT tokens.

> **Important:** the token is sent in the **`Authorize`** header, not in the standard `Authorization` header.
> This makes it convenient to work with browser extensions such as ModHeader.

```
Authorize: Bearer <access_token>
```

How to authenticate:

1. Register: `POST /users/`.
2. Get tokens: `POST /users/token/` with your email and password.
3. Send the `access` token in the `Authorize` header with every request to a protected endpoint.
4. When the `access` token expires, get a new one via `POST /users/token/refresh/`.

Token lifetime (Simple JWT defaults): the `access` token lives 5 minutes, the `refresh` token lives 1 day.

Authorization in Swagger UI: press the **Authorize** button at the top of the page,
paste the value `Bearer <access_token>` (with the `Bearer` prefix) and confirm.
After that Swagger UI sends the `Authorize` header with every request.
Swagger also marks the endpoints that require authentication with a lock icon.

Errors are returned in the standard DRF format, for example `{"detail": "..."}`.
Common codes: `400` invalid data, `401` no or invalid token, `403` not enough rights, `404` object not found.

## Endpoints

### Users

| Method | URL | Auth required | Description |
|--------|-----|---------------|-------------|
| POST | `/users/` | No | Register a new user |
| POST | `/users/token/` | No | Get a pair of JWT tokens (`access`, `refresh`) |
| POST | `/users/token/refresh/` | No | Get a new `access` token using a `refresh` token |
| GET | `/users/me/` | Yes | Get the profile of the current user |
| PUT | `/users/me/` | Yes | Update the profile of the current user |
| PATCH | `/users/me/` | Yes | Partially update the profile of the current user |

#### `POST /users/` — register

Request body:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `email` | string | yes | Unique email, used as the login |
| `password` | string | yes | Password (write only, stored hashed) |

```json
{
  "email": "user@example.com",
  "password": "strongpassword123"
}
```

Response `201 Created`:

```json
{
  "email": "user@example.com"
}
```

#### `POST /users/token/` — get tokens

Request body:

```json
{
  "email": "user@example.com",
  "password": "strongpassword123"
}
```

Response `200 OK`:

```json
{
  "refresh": "<refresh_token>",
  "access": "<access_token>"
}
```

Invalid credentials return `401 Unauthorized`.

#### `POST /users/token/refresh/` — refresh the access token

Request body:

```json
{
  "refresh": "<refresh_token>"
}
```

Response `200 OK`:

```json
{
  "access": "<new_access_token>"
}
```

#### `GET /users/me/` — my profile

Headers: `Authorize: Bearer <access_token>`

Response `200 OK`:

```json
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe"
}
```

Without a valid token the response is `401 Unauthorized`.

#### `PUT /users/me/` and `PATCH /users/me/` — update my profile

Headers: `Authorize: Bearer <access_token>`

| Field | Type | Description |
|-------|------|-------------|
| `email` | string | New email |
| `first_name` | string | First name |
| `last_name` | string | Last name |

`PUT` replaces the profile data, `PATCH` changes only the fields you send.

```json
{
  "first_name": "John",
  "last_name": "Doe"
}
```

### Books

Permissions:

| Who | What they can do |
|-----|------------------|
| Anyone (even unauthenticated) | List books |
| Authenticated user | List books, view a single book |
| Admin (`is_staff`) | Create, update and delete books |

Protected requests must contain the header `Authorize: Bearer <access_token>`
(see [Authentication](#authentication)).
Without a token the response is `401 Unauthorized`;
a token of a non-admin user on an admin-only endpoint returns `403 Forbidden`.

| Method | URL | Who | Description |
|--------|-----|-----|-------------|
| GET | `/books/` | Anyone | Get a list of books |
| POST | `/books/` | Admin | Add a new book |
| GET | `/books/<id>/` | Authenticated | Get detailed info about a book |
| PUT | `/books/<id>/` | Admin | Update a book (all fields) |
| PATCH | `/books/<id>/` | Admin | Partially update a book (also used to manage inventory) |
| DELETE | `/books/<id>/` | Admin | Delete a book |

Book fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Read only |
| `title` | string | Unique title, up to 128 characters |
| `author` | string | Author, up to 128 characters |
| `cover` | string | Cover type: `hard` or `soft` |
| `inventory` | integer | Number of copies available in the library now, must not be negative |
| `daily` | decimal | Daily fee in USD, up to 2 decimal places (max `999.99`) |

#### `GET /books/` — list of books

The list contains short info only: `id`, `title`, `author`, `cover`.

Response `200 OK`:

```json
[
  {
    "id": 1,
    "title": "The Hobbit",
    "author": "J. R. R. Tolkien",
    "cover": "hard"
  }
]
```

#### `GET /books/<id>/` — book details

Headers: `Authorize: Bearer <access_token>`

Response `200 OK`:

```json
{
  "id": 1,
  "title": "The Hobbit",
  "author": "J. R. R. Tolkien",
  "cover": "hard",
  "inventory": 15,
  "daily": "1.50"
}
```

#### `POST /books/` — add a book (admin only)

Headers: `Authorize: Bearer <access_token>`

```json
{
  "title": "The Hobbit",
  "author": "J. R. R. Tolkien",
  "cover": "hard",
  "inventory": 15,
  "daily": "1.50"
}
```

Response `201 Created` contains the created book (detail format).
Invalid data (for example a negative `inventory` or an unknown `cover`) returns `400 Bad Request`.

#### `PUT /books/<id>/` and `PATCH /books/<id>/` — update a book (admin only)

Headers: `Authorize: Bearer <access_token>`

`PUT` requires all fields, `PATCH` changes only the fields you send, for example inventory:

```json
{
  "inventory": 10
}
```

#### `DELETE /books/<id>/` — delete a book (admin only)

Headers: `Authorize: Bearer <access_token>`

Response `204 No Content`.

### Borrowings

A borrowing describes that a user took one book from the library.
All borrowings endpoints require authentication: `Authorize: Bearer <access_token>`.

Permissions:

| Who | What they can do |
|-----|------------------|
| Authenticated user | See and return only **their own** borrowings, borrow a book |
| Admin (`is_staff`) | See and return borrowings of **all** users, filter them by user |

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/borrowings/` | Get a list of borrowings (own for a user, all for an admin) |
| POST | `/borrowings/` | Borrow a book |
| GET | `/borrowings/<id>/` | Get detailed info about a borrowing, including the full book info |
| POST | `/borrowings/<id>/return/` | Return a borrowed book |

Borrowing fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Read only |
| `borrow_date` | date | The date the book was borrowed, set automatically |
| `expected_return_date` | date | The date the user must return the book |
| `actual_return_date` | date or `null` | The date the book was really returned, `null` while the book is not returned |
| `book` | string / object | Book title in the list and when creating, full book object in the detail view |
| `user` | integer | Id of the user who borrowed the book, set automatically |

Date constraints (checked by the database):

- `expected_return_date` must not be earlier than `borrow_date`;
- `actual_return_date` is either empty or not earlier than `borrow_date`.

When a book is deleted, its borrowings are deleted too.
When a user is deleted, the `user` field of their borrowings becomes `null`.

#### `GET /borrowings/` — list of borrowings

Headers: `Authorize: Bearer <access_token>`

A regular user gets only their own borrowings, an admin gets borrowings of all users.
The list is sorted by `borrow_date`.

Query parameters (all optional):

| Parameter | Type | Who | Description |
|-----------|------|-----|-------------|
| `is_active` | `true` / `false` | Everyone | `true` — only borrowings that are not returned yet (`actual_return_date` is `null`), `false` — only returned borrowings. Without the parameter all borrowings are returned |
| `user_id` | integer | Admin only | Show borrowings of this user only. Without the parameter an admin sees all users. For a regular user the parameter is ignored |

Examples:

```
GET /borrowings/?is_active=true
GET /borrowings/?user_id=2
GET /borrowings/?user_id=2&is_active=true
```

Response `200 OK`:

```json
[
  {
    "id": 1,
    "borrow_date": "2026-12-08",
    "expected_return_date": "2026-12-15",
    "actual_return_date": null,
    "user": 1,
    "book": "The Hobbit"
  }
]
```

#### `POST /borrowings/` — borrow a book

Headers: `Authorize: Bearer <access_token>`

Request body:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `book` | string | yes | Title of a book that is in stock (`inventory` > 0). Book titles are unique |
| `expected_return_date` | date | yes | Date the book must be returned, `YYYY-MM-DD`, not in the past |

```json
{
  "book": "The Hobbit",
  "expected_return_date": "2026-12-20"
}
```

What happens:

- `user` is taken from the token, it cannot be passed in the request;
- `borrow_date` is set to today automatically, `actual_return_date` stays `null`;
- the `inventory` of the book is decreased by 1;
- the borrowing is created and the `inventory` is decreased in a single database transaction
  with the book row locked, so two users cannot take the last copy at the same time.

Response `201 Created`:

```json
{
  "id": 2,
  "borrow_date": "2026-12-13",
  "expected_return_date": "2026-12-20",
  "actual_return_date": null,
  "user": 1,
  "book": "The Hobbit"
}
```

Errors:

| Code | When |
|------|------|
| 400 | The book does not exist or its `inventory` is 0 |
| 400 | `expected_return_date` is in the past or has a wrong format |
| 401 | The request is not authenticated |

#### `GET /borrowings/<id>/` — borrowing details

Headers: `Authorize: Bearer <access_token>`

A regular user can open only their own borrowing, an admin can open any borrowing.

Response `200 OK`, the `book` field contains the full book info:

```json
{
  "id": 1,
  "borrow_date": "2026-12-08",
  "expected_return_date": "2026-12-15",
  "actual_return_date": null,
  "user": 1,
  "book": {
    "id": 1,
    "title": "The Hobbit",
    "author": "J. R. R. Tolkien",
    "cover": "hard",
    "inventory": 15,
    "daily": "1.50"
  }
}
```

Errors:

| Code | When |
|------|------|
| 401 | The request is not authenticated |
| 403 | A regular user opens a borrowing of another user |
| 404 | The borrowing does not exist |

#### `POST /borrowings/<id>/return/` — return a book

Headers: `Authorize: Bearer <access_token>`

The request has no body, the borrowing is taken from the `<id>` in the URL.
A regular user can return only their own borrowings, an admin can return any borrowing.

What happens:

- `actual_return_date` is set to today;
- the `inventory` of the book is increased by 1;
- both changes are made in a single database transaction.

A borrowing cannot be returned twice.

Response `200 OK` contains the updated borrowing in the detail format (with the full book info):

```json
{
  "id": 1,
  "borrow_date": "2026-12-08",
  "expected_return_date": "2026-12-15",
  "actual_return_date": "2026-12-13",
  "user": 1,
  "book": {
    "id": 1,
    "title": "The Hobbit",
    "author": "J. R. R. Tolkien",
    "cover": "hard",
    "inventory": 16,
    "daily": "1.50"
  }
}
```

Errors:

| Code | When |
|------|------|
| 400 | The borrowing has already been returned |
| 401 | The request is not authenticated |
| 403 | A regular user returns a borrowing of another user |
| 404 | The borrowing does not exist |

## Tests and coverage

Run the tests:

```bash
python manage.py test
```

Run the tests with a coverage report (the project requires 60%+ coverage of custom code):

```bash
coverage run manage.py test
coverage report -m
```

The tests cover the users, books and borrowings apps: registration and JWT, permissions,
borrowing creation with inventory checks, filtering, access restrictions and returning a book.

## Code style

```bash
black .
flake8
```

The flake8 settings are stored in `.flake8`.

## Project structure

```
core/            project settings and root URLs
user/            users app: custom user model, serializers, views, tests
book/            books app: book model, serializers, viewset, tests
borrowing/       borrowings app: borrowing model, serializers, views, tests
manage.py
requirements.txt
.env.sample      example of environment variables
.flake8          flake8 configuration
```
