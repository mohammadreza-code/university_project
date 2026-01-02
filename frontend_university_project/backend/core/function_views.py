from rest_framework.decorators import api_view, permission_classes
from rest_framework import permissions, status
from rest_framework.response import Response
from .models import Task


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def transition_task_status(request):
    task_id = request.data.get('taskId')
    new_status = request.data.get('status')
    
    if not task_id or not new_status:
        return Response({
            'success': False,
            'data': None,
            'message': 'taskId and status are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        task = Task.objects.get(id=task_id)
        
        # Check permissions
        user = request.user
        if not user.is_admin and task.assignee != user:
            return Response({
                'success': False,
                'data': None,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Validate status transition
        valid_statuses = ['todo', 'in_progress', 'done', 'blocked']
        if new_status not in valid_statuses:
            return Response({
                'success': False,
                'data': None,
                'message': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        task.status = new_status
        task.save()
        
        from .serializers import TaskSerializer
        serializer = TaskSerializer(task)
        
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Task status updated successfully'
        })
    
    except Task.DoesNotExist:
        return Response({
            'success': False,
            'data': None,
            'message': 'Task not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def generate_report(request):
    user_id = request.data.get('user_id')
    language = request.data.get('language', 'fa')
    
    user = request.user
    
    # Check if user is requesting their own report or is admin
    if not user.is_admin and str(user.id) != str(user_id):
        return Response({
            'success': False,
            'data': None,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        from accounts.models import User
        report_user = User.objects.get(id=user_id)
        
        # Get user's tasks
        if user.is_admin:
            tasks = Task.objects.filter(assignee=report_user)
        else:
            tasks = Task.objects.filter(assignee=report_user)
        
        # Generate simple text report (in production, use a PDF library)
        report_lines = []
        if language == 'fa':
            report_lines.append(f"گزارش کاربر: {report_user.full_name}")
            report_lines.append(f"ایمیل: {report_user.email}")
            report_lines.append(f"تعداد تسک‌ها: {tasks.count()}")
            report_lines.append(f"تسک‌های انجام شده: {tasks.filter(status='done').count()}")
            report_lines.append(f"تسک‌های در حال انجام: {tasks.filter(status='in_progress').count()}")
            report_lines.append(f"تسک‌های باقی‌مانده: {tasks.filter(status='todo').count()}")
        else:
            report_lines.append(f"User Report: {report_user.full_name}")
            report_lines.append(f"Email: {report_user.email}")
            report_lines.append(f"Total Tasks: {tasks.count()}")
            report_lines.append(f"Completed Tasks: {tasks.filter(status='done').count()}")
            report_lines.append(f"In Progress Tasks: {tasks.filter(status='in_progress').count()}")
            report_lines.append(f"Todo Tasks: {tasks.filter(status='todo').count()}")
        
        report_text = '\n'.join(report_lines)
        
        # Return as text (in production, generate PDF)
        from django.http import HttpResponse
        response = HttpResponse(report_text, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="report-{user_id}.txt"'
        return response
    
    except User.DoesNotExist:
        return Response({
            'success': False,
            'data': None,
            'message': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)

