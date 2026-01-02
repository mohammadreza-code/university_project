# Backend Setup Guide

## Quick Start

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create `.env` file:**
   ```env
   SECRET_KEY=django-insecure-change-this-in-production
   DEBUG=True
   METIS_AI_API_KEY=your-api-key-here
   OPENAI_API_KEY=your-openai-key-here
   ```

4. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run server:**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000`

## Project Structure

```
backend/
├── accounts/          # User authentication and management
├── core/             # Main business logic (Projects, Tasks, etc.)
├── chatbot/          # AI chatbot integration
├── flowboard_backend/ # Django project settings
└── manage.py         # Django management script
```

## API Endpoints

All endpoints are prefixed with `/api/`

### Authentication
- `POST /api/auth/register/` - Register
- `POST /api/auth/login/` - Login
- `GET /api/auth/me/` - Get current user
- `PUT /api/auth/me/` - Update current user

### Entities
- `/api/users/` - User CRUD
- `/api/projects/` - Project CRUD
- `/api/tasks/` - Task CRUD
- `/api/comments/` - Comment CRUD
- `/api/time-entries/` - Time entry CRUD
- `/api/notifications/` - Notification CRUD
- `/api/achievements/` - Achievement CRUD
- `/api/challenges/` - Challenge CRUD
- `/api/challenge-submissions/` - Challenge submission CRUD

All entity endpoints support:
- `GET /api/{entity}/` - List (with `?orderBy=field`)
- `GET /api/{entity}/{id}/` - Retrieve
- `POST /api/{entity}/` - Create
- `PUT /api/{entity}/{id}/` - Update
- `DELETE /api/{entity}/{id}/` - Delete
- `GET /api/{entity}/filter/` - Filter (with query params)

## Response Format

All responses follow this format:
```json
{
  "success": true,
  "data": {...},
  "message": "Optional message"
}
```

## Authentication

Use JWT tokens in the Authorization header:
```
Authorization: Bearer <token>
```

Tokens are returned on login/register and stored in localStorage by the frontend.

