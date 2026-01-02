from rest_framework.decorators import api_view, permission_classes
from rest_framework import permissions, status
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from .models import Task, Project, TimeEntry
from accounts.models import User


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_reports(request):
    project_id = request.query_params.get('projectId')
    user = request.user
    
    if project_id:
        try:
            project = Project.objects.get(id=project_id)
            if not user.is_admin:
                # Check if user has tasks in this project
                if not Task.objects.filter(project=project, assignee=user).exists():
                    return Response({
                        'success': False,
                        'data': None,
                        'message': 'Permission denied'
                    }, status=status.HTTP_403_FORBIDDEN)
            
            tasks = Task.objects.filter(project=project)
        except Project.DoesNotExist:
            return Response({
                'success': False,
                'data': None,
                'message': 'Project not found'
            }, status=status.HTTP_404_NOT_FOUND)
    else:
        if user.is_admin:
            tasks = Task.objects.all()
        else:
            tasks = Task.objects.filter(assignee=user)
    
    # Calculate time tracking statistics
    time_entries = TimeEntry.objects.filter(task__in=tasks)
    total_hours = time_entries.aggregate(Sum('hours'))['hours__sum'] or 0
    estimated_hours = tasks.aggregate(Sum('estimate_hours'))['estimate_hours__sum'] or 0
    
    # Status distribution
    status_distribution = {
        'TODO': tasks.filter(status='todo').count(),
        'IN_PROGRESS': tasks.filter(status='in_progress').count(),
        'IN_REVIEW': tasks.filter(status='in_review').count(),
        'BLOCKED': tasks.filter(status='blocked').count(),
        'DONE': tasks.filter(status='done').count(),
    }
    
    # Priority distribution
    priority_distribution = {
        'LOW': tasks.filter(priority='low').count(),
        'MEDIUM': tasks.filter(priority='medium').count(),
        'HIGH': tasks.filter(priority='high').count(),
        'URGENT': tasks.filter(priority='urgent').count(),
    }
    
    # Project statistics
    project_stats = []
    projects = Project.objects.filter(tasks__in=tasks).distinct()
    for project in projects:
        project_tasks = tasks.filter(project=project)
        project_time = TimeEntry.objects.filter(task__in=project_tasks).aggregate(Sum('hours'))['hours__sum'] or 0
        project_stats.append({
            'id': project.id,
            'name': project.name,
            'total': project_tasks.count(),
            'completed': project_tasks.filter(status='done').count(),
            'progress': project_tasks.filter(status='in_progress').count(),
            'total_hours': project_time,
        })
    
    # User time tracking (only for admins)
    user_time_tracking = []
    if user.is_admin:
        members = User.objects.filter(role='member')
        for member in members:
            member_tasks = tasks.filter(assignee=member)
            member_time_entries = TimeEntry.objects.filter(task__in=member_tasks, user=member)
            total_member_hours = member_time_entries.aggregate(Sum('hours'))['hours__sum'] or 0
            task_time_breakdown = []
            for task in member_tasks:
                task_time = TimeEntry.objects.filter(task=task, user=member).aggregate(Sum('hours'))['hours__sum'] or 0
                if task_time > 0:
                    task_time_breakdown.append({
                        'task_id': task.id,
                        'task_title': task.title,
                        'project_name': task.project.name if task.project else None,
                        'hours': task_time,
                    })
            if total_member_hours > 0 or member_tasks.count() > 0:
                user_time_tracking.append({
                    'user_id': member.id,
                    'user_name': member.full_name,
                    'user_email': member.email,
                    'total_hours': total_member_hours,
                    'total_tasks': member_tasks.count(),
                    'completed_tasks': member_tasks.filter(status='done').count(),
                    'tasks': task_time_breakdown,
                })
    
    # Generate report data
    report_data = {
        'totalTasks': tasks.count(),
        'completedTasks': tasks.filter(status='done').count(),
        'completionRate': round((tasks.filter(status='done').count() / tasks.count() * 100) if tasks.count() > 0 else 0, 2),
        'totalHours': round(total_hours, 2),
        'estimatedHours': round(estimated_hours, 2),
        'statusDistribution': status_distribution,
        'priorityDistribution': priority_distribution,
        'projectStats': project_stats,
        'userTimeTracking': user_time_tracking,
    }
    
    return Response({
        'success': True,
        'data': report_data,
        'message': ''
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_user_report(request, user_id):
    user = request.user
    
    # Check permissions
    if not user.is_admin and str(user.id) != str(user_id):
        return Response({
            'success': False,
            'data': None,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        report_user = User.objects.get(id=user_id)
        tasks = Task.objects.filter(assignee=report_user)
        
        # Calculate time tracking for this user
        time_entries = TimeEntry.objects.filter(task__in=tasks, user=report_user)
        total_hours = time_entries.aggregate(Sum('hours'))['hours__sum'] or 0
        
        # Task time breakdown
        task_time_breakdown = []
        for task in tasks:
            task_time = TimeEntry.objects.filter(task=task, user=report_user).aggregate(Sum('hours'))['hours__sum'] or 0
            if task_time > 0:
                task_time_breakdown.append({
                    'task_id': task.id,
                    'task_title': task.title,
                    'project_name': task.project.name if task.project else None,
                    'status': task.status,
                    'hours': task_time,
                })
        
        report_data = {
            'user': {
                'id': report_user.id,
                'email': report_user.email,
                'full_name': report_user.full_name,
            },
            'total_tasks': tasks.count(),
            'todo_tasks': tasks.filter(status='todo').count(),
            'in_progress_tasks': tasks.filter(status='in_progress').count(),
            'done_tasks': tasks.filter(status='done').count(),
            'blocked_tasks': tasks.filter(status='blocked').count(),
            'total_hours': round(total_hours, 2),
            'task_time_breakdown': task_time_breakdown,
        }
        
        return Response({
            'success': True,
            'data': report_data,
            'message': ''
        })
    
    except User.DoesNotExist:
        return Response({
            'success': False,
            'data': None,
            'message': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)

