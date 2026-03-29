# TaskFlow — Django REST API Task Manager

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.0-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.15-red?style=for-the-badge&logo=django&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

*A production-ready REST API with JWT authentication, role-based access control, and a premium dark-mode frontend.*

</div>

---

## 📌 Project Overview

**TaskFlow** is a full-stack internship project demonstrating clean, scalable REST API design using Django and Django REST Framework. It provides:

- Secure JWT-based user authentication (access + refresh tokens)
- Role-based access control (Admin sees all tasks; User sees their own)
- Full CRUD for Tasks with filtering, search, and pagination
- Interactive Swagger UI documentation
- A premium dark-mode HTML/CSS/JS frontend

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🔐 Authentication | Register, Login, Logout, Token Refresh |
| 👥 RBAC | Admin vs User roles with object-level permissions |
| 📦 Task CRUD | Create, Read, Update, Delete tasks with filters |
| 🔍 Search & Filter | Filter by status/priority, full-text search |
| 📊 Stats API | Aggregate task counts by status and priority |
| 📄 Swagger Docs | Interactive API docs at `/swagger/` and `/redoc/` |
| 🎨 Frontend UI | Login, Register, Dashboard with real-time CRUD |
| 🔄 Token Rotation | Refresh tokens blacklisted on rotation |
| ✅ Input Validation | Full serializer-level and client-side validation |
| 🌐 CORS | Configured for local frontend development |

---

## 🛠 Tech Stack

### Backend
- **Python 3.11+**
- **Django 5.0** — web framework
- **Django REST Framework 3.15** — REST API toolkit
- **djangorestframework-simplejwt** — JWT authentication
- **drf-yasg** — Swagger / ReDoc documentation
- **django-cors-headers** — Cross-Origin Resource Sharing
- **python-decouple** — `.env` configuration management
- **SQLite** (dev) — easily swappable to PostgreSQL

### Frontend
- **HTML5** — semantic markup
- **Vanilla CSS** — custom design system with CSS variables
- **Vanilla JavaScript** — no framework, clean modular code

---

## 📁 Project Structure

```
web app/
├── venv/                          # Python virtual environment
├── requirements.txt               # Python dependencies
├── setup.ps1                      # One-shot bootstrap script
├── git_setup.ps1                  # Git init & commit script
│
├── backend/
│   ├── manage.py
│   ├── .env                       # Environment variables
│   ├── db.sqlite3                 # SQLite database (auto-created)
│   │
│   ├── taskmanager/               # Django project package
│   │   ├── settings/
│   │   │   ├── base.py            # Shared settings
│   │   │   └── development.py     # Dev overrides + logging
│   │   ├── urls.py                # Root URL config + Swagger
│   │   ├── utils.py               # Custom exception handler
│   │   └── wsgi.py
│   │
│   ├── accounts/                  # Auth app
│   │   ├── models.py              # Custom User model (role field)
│   │   ├── serializers.py         # Register + JWT serializers
│   │   ├── views.py               # Register, Login, Logout, /me
│   │   ├── urls.py
│   │   └── admin.py
│   │
│   └── tasks/                     # Tasks CRUD app
│       ├── models.py              # Task model
│       ├── serializers.py         # Task serializers
│       ├── views.py               # TaskViewSet + stats
│       ├── urls.py
│       ├── permissions.py         # IsAdminRole, IsOwnerOrAdmin
│       └── admin.py
│
└── frontend/
    ├── index.html                 # Login page
    ├── register.html              # Registration page
    ├── dashboard.html             # Task dashboard
    ├── css/
    │   └── style.css              # Dark-mode design system
    └── js/
        ├── auth.js                # JWT handling, login/register
        └── tasks.js               # Task CRUD, filters, modals
```

---

## 🚀 Setup Instructions

### Prerequisites

- Python 3.11+ installed ([python.org](https://python.org))
- Git installed
- PowerShell (Windows) or bash (Linux/macOS)

### Step 1 — Clone / Navigate to the project

```powershell
cd "c:\Users\DELL\OneDrive\ドキュメント\Desktop\web app"
```

### Step 2 — Run the bootstrap script

```powershell
.\setup.ps1
```

This single script will:
1. Create a Python virtual environment (`venv/`)
2. Install all dependencies from `requirements.txt`
3. Run database migrations
4. Create a default admin superuser (`admin` / `Admin@1234`)

### Step 3 — Start the development server

```powershell
.\venv\Scripts\python.exe backend\manage.py runserver
```

The API is now live at: **http://127.0.0.1:8000**

### Step 4 — Open the frontend

Open `frontend/index.html` directly in your browser, or use a Live Server extension in VS Code.

> **Note**: The frontend expects the Django server at `http://127.0.0.1:8000`. Make sure it's running before logging in.

---

## 📡 API Endpoints

Base URL: `http://127.0.0.1:8000/api/v1`

### 🔐 Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `POST` | `/auth/register/` | Register new user | ❌ |
| `POST` | `/auth/login/` | Login, get tokens | ❌ |
| `POST` | `/auth/token/refresh/` | Refresh access token | ❌ |
| `POST` | `/auth/logout/` | Blacklist refresh token | ✅ |
| `GET` | `/auth/me/` | Get current user profile | ✅ |

### 📦 Tasks

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| `GET` | `/tasks/` | List tasks (filtered by role) | ✅ |
| `POST` | `/tasks/` | Create a new task | ✅ |
| `GET` | `/tasks/{id}/` | Retrieve a task | ✅ |
| `PUT` | `/tasks/{id}/` | Full update | ✅ (owner/admin) |
| `PATCH` | `/tasks/{id}/` | Partial update | ✅ (owner/admin) |
| `DELETE` | `/tasks/{id}/` | Delete a task | ✅ (owner/admin) |
| `GET` | `/tasks/stats/` | Task statistics | ✅ |

### Query Parameters (Task List)

| Parameter | Values | Description |
|-----------|--------|-------------|
| `status` | `pending`, `in_progress`, `completed`, `cancelled` | Filter by status |
| `priority` | `low`, `medium`, `high`, `urgent` | Filter by priority |
| `search` | any string | Search title and description |
| `page` | integer | Pagination |

### 📄 Documentation

| URL | Description |
|-----|-------------|
| `/swagger/` | Swagger UI — interactive, try requests in-browser |
| `/redoc/` | ReDoc — clean, readable documentation |
| `/swagger.json` | Raw OpenAPI JSON schema |

---

## 🔑 Authentication Flow

```
1. REGISTER
   POST /api/v1/auth/register/
   Body: { username, email, password, password2 }
   → 201 Created: user profile

2. LOGIN
   POST /api/v1/auth/login/
   Body: { username, password }
   → 200 OK: { access, refresh, user: { id, username, role, ... } }

3. USE ACCESS TOKEN
   All protected requests:
   Header: Authorization: Bearer <access_token>
   Access token expires in 1 hour.

4. REFRESH
   POST /api/v1/auth/token/refresh/
   Body: { refresh }
   → 200 OK: { access, refresh (rotated) }
   Old refresh token is automatically blacklisted.

5. LOGOUT
   POST /api/v1/auth/logout/
   Header: Authorization: Bearer <access_token>
   Body: { refresh }
   → 200 OK: refresh token blacklisted
```

The JWT payload includes custom claims:
```json
{
  "user_id": 1,
  "username": "john",
  "email": "john@example.com",
  "role": "user",
  "exp": 1234567890
}
```

---

## 📝 Sample Requests & Responses

### Register

```http
POST /api/v1/auth/register/
Content-Type: application/json

{
  "username": "john",
  "email": "john@example.com",
  "password": "SecurePass@123",
  "password2": "SecurePass@123",
  "first_name": "John",
  "last_name": "Doe"
}
```

```json
{
  "success": true,
  "status_code": 201,
  "message": "Account created successfully. You can now log in.",
  "data": {
    "id": 2,
    "username": "john",
    "email": "john@example.com",
    "role": "user",
    "date_joined": "2024-01-15T10:30:00Z"
  }
}
```

### Login

```http
POST /api/v1/auth/login/
Content-Type: application/json

{
  "username": "john",
  "password": "SecurePass@123"
}
```

```json
{
  "success": true,
  "status_code": 200,
  "message": "Login successful.",
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGci...",
    "user": { "id": 2, "username": "john", "role": "user" }
  }
}
```

### Create Task

```http
POST /api/v1/tasks/
Authorization: Bearer eyJ0eXAiOiJKV1Qi...
Content-Type: application/json

{
  "title": "Build REST API",
  "description": "Implement all CRUD endpoints with JWT",
  "status": "in_progress",
  "priority": "high",
  "due_date": "2024-02-01"
}
```

```json
{
  "success": true,
  "status_code": 201,
  "message": "Task created successfully.",
  "data": {
    "id": 5,
    "title": "Build REST API",
    "status": "in_progress",
    "priority": "high",
    "due_date": "2024-02-01",
    "created_by": { "id": 2, "username": "john", "role": "user" },
    "created_at": "2024-01-15T10:45:00Z"
  }
}
```

### Error Response (validation failure)

```json
{
  "success": false,
  "status_code": 400,
  "message": "Validation failed. Please check the errors field.",
  "errors": {
    "title": ["Title must be at least 3 characters long."],
    "due_date": ["Due date cannot be in the past."]
  }
}
```

---

## 👥 Role-Based Access Control

| Action | Admin | User |
|--------|-------|------|
| Create task | ✅ | ✅ |
| Read own tasks | ✅ | ✅ |
| Read all users' tasks | ✅ | ❌ |
| Update own tasks | ✅ | ✅ |
| Update any task | ✅ | ❌ |
| Delete own tasks | ✅ | ✅ |
| Delete any task | ✅ | ❌ |
| View task stats (all) | ✅ | own only |
| Django Admin panel | ✅ | ❌ |

**Admin accounts** must be created via Django admin or the `createsuperuser` command — self-registration as admin is blocked.

---

## 🗄️ Database Design

### User Model (`accounts_user`)

| Field | Type | Notes |
|-------|------|-------|
| `id` | BigAutoField | Primary key |
| `username` | CharField(150) | Unique |
| `email` | EmailField | Unique, required |
| `password` | CharField | Hashed (Django PBKDF2) |
| `role` | CharField(10) | `admin` \| `user` |
| `first_name` | CharField | Optional |
| `last_name` | CharField | Optional |
| `bio` | TextField | Optional profile bio |
| `avatar_url` | URLField | Optional avatar |
| `date_joined` | DateTimeField | Auto |
| `last_login` | DateTimeField | Auto |

### Task Model (`tasks_task`)

| Field | Type | Notes |
|-------|------|-------|
| `id` | BigAutoField | Primary key |
| `title` | CharField(255) | Required, min 3 chars |
| `description` | TextField | Optional |
| `status` | CharField(20) | `pending` \| `in_progress` \| `completed` \| `cancelled` |
| `priority` | CharField(10) | `low` \| `medium` \| `high` \| `urgent` |
| `due_date` | DateField | Optional, cannot be in the past |
| `created_by` | ForeignKey(User) | CASCADE |
| `created_at` | DateTimeField | Auto |
| `updated_at` | DateTimeField | Auto |

**Indexes**: `(created_by, status)` and `(created_by, priority)` for fast filtered queries.

---

## 🌐 How to Run the Frontend

1. Make sure the Django server is running on `http://127.0.0.1:8000`
2. Open `frontend/index.html` in your browser
3. Register a new account or log in with: `admin` / `Admin@1234`
4. The dashboard loads your tasks automatically

**Tip for local development**: Use VS Code's **Live Server** extension (right-click `index.html` → "Open with Live Server"). CORS is configured to allow connections from `localhost:5500`.

---

## 🔒 Security Implementation

- **Password hashing**: Django's default PBKDF2 + SHA256 (100,000 iterations)
- **JWT access tokens**: Short-lived (1 hour), signed with HS256
- **Refresh token rotation**: Each refresh issues a new token; the old one is blacklisted
- **Input sanitization**: All inputs validated through DRF serializers
- **Object-level permissions**: Users cannot touch other users' tasks
- **Admin self-registration blocked**: Role escalation via API is prevented
- **Environment variables**: All secrets in `.env`, never hardcoded
- **CORS**: Restricted to specific origins in production

---

## 🚀 Future Scalability Improvements

### Microservices Architecture
Split `accounts` and `tasks` into independent microservices with their own databases. Add an API Gateway (e.g., Kong or Nginx) to route requests. Use message queues (RabbitMQ / Kafka) for inter-service communication.

### Load Balancing
Deploy multiple Django instances behind an Nginx or HAProxy load balancer. Use `gunicorn` with multiple workers. Session stickiness not required since auth is stateless JWT.

### Caching (Redis)
- Cache task list results in Redis with appropriate TTL
- Use `django-redis` as the cache backend
- Cache JWT token validation to reduce DB lookups

### PostgreSQL in Production
Replace SQLite with PostgreSQL for concurrent writes, full-text search (`tsvector`), and JSONB fields.

### Docker Setup
```dockerfile
# Containerise Django + Nginx + PostgreSQL + Redis
docker-compose up --build
```

### Rate Limiting
Add `djangorestframework-simplejwt` throttling or an Nginx `limit_req` zone to prevent brute-force attacks on the login endpoint.

---

## 👨‍💻 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `Admin@1234` |

> **Change these immediately in any non-local environment.**

---

## 📜 Git Commit History

```
Initial Django project setup with modular settings
Added custom User model with role-based access
Implemented JWT authentication (register, login, token refresh)
Implemented Task CRUD APIs with role-based permissions
Added Swagger API documentation
Added frontend UI (login, register, dashboard)
Final cleanup and README
```

---

## 📄 License

MIT License — free to use for internship and portfolio purposes.
