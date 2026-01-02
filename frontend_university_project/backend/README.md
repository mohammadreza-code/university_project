# FlowBoard Backend

Django REST API backend for FlowBoard project management system.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file from `.env.example`:
```bash
cp .env.example .env
```

3. Update `.env` with your OpenAI API key:
```
OPENAI_API_KEY=your-api-key-here
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser (optional):
```bash
python manage.py createsuperuser
```

6. Run development server:
```bash
python manage.py runserver 8080
```

The API will be available at `http://localhost:8080/api/`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/me` - Update current user

### Entities
- `GET /api/users` - List users
- `GET /api/projects` - List projects
- `GET /api/tasks` - List tasks
- `GET /api/comments` - List comments
- `GET /api/time-entries` - List time entries
- `GET /api/notifications` - List notifications
- `GET /api/achievements` - List achievements
- `GET /api/challenges` - List challenges

All entities support CRUD operations (GET, POST, PUT, DELETE) and filter endpoints.

### Functions
- `POST /api/functions/transition-task-status` - Change task status
- `POST /api/functions/generate-report` - Generate user report

### Chatbot
- `POST /api/chatbot/message` - Send message to AI chatbot
- `GET /api/chatbot/history/<user_id>` - Get chat history

### Reports
- `GET /api/reports` - Get reports
- `GET /api/reports/user/<user_id>` - Get user report

### Task Logs
- `GET /api/task-logs/task/<task_id>` - Get logs by task
- `GET /api/task-logs/user/<user_id>` - Get logs by user
- `GET /api/task-logs/my-logs` - Get current user logs

## Roles

- **admin**: Can create and manage all tasks and projects
- **member**: Can only view and manage their assigned tasks

## Authentication

All endpoints (except register/login) require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <token>
```

