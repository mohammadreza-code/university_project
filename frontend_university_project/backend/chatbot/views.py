from rest_framework.decorators import api_view, permission_classes
from rest_framework import permissions, status
from rest_framework.response import Response
from django.conf import settings
import openai
import json


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_message(request):
    message = request.data.get('message')
    context = request.data.get('context', {})
    
    if not message:
        return Response({
            'success': False,
            'data': None,
            'message': 'Message is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if not settings.OPENAI_API_KEY:
        return Response({
            'success': False,
            'data': None,
            'message': 'OpenAI API key not configured'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    try:
        # Prepare context for the AI
        user = request.user
        from core.models import Project, Task, TimeEntry
        from django.utils import timezone
        from datetime import timedelta
        
        # Get actual data from database for better context
        total_tasks = Task.objects.count()
        in_progress_tasks = Task.objects.filter(status='in_progress').count()
        todo_tasks = Task.objects.filter(status='todo').count()
        overdue_tasks = Task.objects.filter(
            deadline__lt=timezone.now(),
            status__in=['todo', 'in_progress']
        ).count()
        active_projects = Project.objects.filter(status='active').count()
        
        # Build comprehensive system prompt focused on management assistance
        system_prompt = f"""You are a specialized management assistant for programming team managers. 
Your ONLY purpose is to help with project management, task management, team coordination, and development workflow questions.

IMPORTANT RULES:
1. ONLY answer questions related to:
   - Project management and task assignment
   - Team coordination and workload distribution
   - Development workflow and best practices
   - Task prioritization and deadlines
   - Team productivity and performance
   - Project status and progress tracking
   - Time tracking and resource allocation
   - Code review processes and quality assurance
   - Sprint planning and agile methodologies
   - Technical debt management
   - Team member performance and feedback

2. DO NOT answer questions about:
   - General knowledge unrelated to software development management
   - Personal advice or non-work topics
   - Cooking, sports, entertainment, or other unrelated topics
   - Questions that are not related to managing a programming team

3. If asked about something unrelated to programming team management, politely redirect:
   "I'm specialized in helping with programming team management. How can I assist you with your projects, tasks, or team coordination?"

Current User: {user.full_name} ({user.email})
User Role: {user.role}
"""
        
        # Add project and task statistics
        system_prompt += f"\nCurrent Project Statistics:\n"
        system_prompt += f"- Total Tasks: {total_tasks}\n"
        system_prompt += f"- In Progress Tasks: {in_progress_tasks}\n"
        system_prompt += f"- Todo Tasks: {todo_tasks}\n"
        system_prompt += f"- Overdue Tasks: {overdue_tasks}\n"
        system_prompt += f"- Active Projects: {active_projects}\n"
        
        # Add context from request if provided
        if context:
            system_prompt += f"\nAdditional Context:\n"
            if context.get('totalTasks'):
                system_prompt += f"- Total tasks (from context): {context.get('totalTasks')}\n"
            if context.get('inProgressTasks'):
                system_prompt += f"- In progress tasks (from context): {context.get('inProgressTasks')}\n"
            if context.get('todoTasks'):
                system_prompt += f"- Todo tasks (from context): {context.get('todoTasks')}\n"
            if context.get('overdueTasks'):
                system_prompt += f"- Overdue tasks (from context): {context.get('overdueTasks')}\n"
            if context.get('activeProjects'):
                system_prompt += f"- Active projects (from context): {context.get('activeProjects')}\n"
        
        language = context.get('language', user.language or 'fa')
        if language == 'fa':
            system_prompt += "\n\nلطفاً به فارسی پاسخ دهید. شما یک دستیار مدیریت تیم برنامه‌نویسی هستید و فقط در مورد مدیریت پروژه، تسک‌ها، هماهنگی تیم و فرآیندهای توسعه کمک می‌کنید."
        else:
            system_prompt += "\n\nPlease respond in English. You are a programming team management assistant focused only on project management, tasks, team coordination, and development processes."
        
        # Call OpenAI API - Support both old and new API versions
        try:
            # Try new OpenAI API (v1.0+)
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                max_tokens=800,
                temperature=0.7
            )
            ai_response = response.choices[0].message.content
        except ImportError:
            # Fall back to old OpenAI API (<1.0)
            openai.api_key = settings.OPENAI_API_KEY
            
            # Check if message is related to management (simple keyword check)
            management_keywords = [
                'task', 'project', 'team', 'member', 'assign', 'deadline', 'priority',
                'sprint', 'agile', 'workflow', 'progress', 'status', 'kanban', 'board',
                'time', 'track', 'report', 'performance', 'review', 'code', 'deploy',
                'bug', 'issue', 'feature', 'development', 'programming', 'developer',
                'تسک', 'پروژه', 'تیم', 'اعضا', 'اختصاص', 'مهلت', 'اولویت', 'اسپرینت',
                'پیشرفت', 'وضعیت', 'کانبان', 'بورد', 'زمان', 'گزارش', 'عملکرد', 'بررسی'
            ]
            
            message_lower = message.lower()
            is_management_related = any(keyword in message_lower for keyword in management_keywords)
            
            if not is_management_related:
                # If not clearly management-related, add a gentle reminder
                system_prompt += "\n\nNote: The user's question may not be directly related to team management. Please politely redirect if it's not about project/task management."
            
            response = openai.ChatCompletion.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
        
        return Response({
            'success': True,
            'data': {
                'response': ai_response
            },
            'message': ''
        })
    
    except Exception as e:
        return Response({
            'success': False,
            'data': None,
            'message': f'Error calling OpenAI API: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_history(request, user_id):
    # Check permissions
    user = request.user
    if not user.is_admin and str(user.id) != str(user_id):
        return Response({
            'success': False,
            'data': None,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Placeholder - in production, store chat history in database
    return Response({
        'success': True,
        'data': [],
        'message': ''
    })
