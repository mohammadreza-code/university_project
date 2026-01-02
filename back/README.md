# FlowBoard Backend

Clean and modern Django REST API backend for FlowBoard project management system.

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file in the backend directory:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
METIS_AI_API_KEY=your-metis-ai-api-key-here
OPENAI_API_KEY=your-openai-api-key-here
```

4. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login user
- `GET /api/auth/me/` - Get current user
- `PUT /api/auth/update-me/` - Update current user
- `POST /api/auth/forgot-password/` - Request password reset
- `POST /api/auth/reset-password/` - Reset password

### Entities (CRUD)
- `/api/users/` - User management
- `/api/projects/` - Project management
- `/api/tasks/` - Task management
- `/api/comments/` - Comment management
- `/api/time-entries/` - Time entry management
- `/api/notifications/` - Notification management
- `/api/achievements/` - Achievement management
- `/api/challenges/` - Challenge management
- `/api/challenge-submissions/` - Challenge submission management

### Functions
- `POST /api/functions/transition-task-status/` - Change task status
- `POST /api/functions/generate-report/` - Generate reports

### Reports
- `GET /api/reports/` - Get reports
- `GET /api/reports/user/<user_id>/` - Get user report

### Task Logs
- `GET /api/task-logs/task/<task_id>/` - Get logs by task
- `GET /api/task-logs/user/<user_id>/` - Get logs by user
- `GET /api/task-logs/my-logs/` - Get current user logs

### Chatbot
- `POST /api/chatbot/message/` - Send message to chatbot
- `GET /api/chatbot/history/<user_id>/` - Get chat history

## Response Format

All API responses follow this format:
```json
{
  "success": true,
  "data": {...},
  "message": "Optional message"
}
```

## Authentication

The API uses JWT tokens. Include the token in the Authorization header:
```
Authorization: Bearer <token>
```

