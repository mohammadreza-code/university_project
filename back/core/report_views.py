from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import Task, Project, TimeEntry
from accounts.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_reports(request):
    try:
        user = request.user
        project_id = request.query_params.get('projectId')
        
        if project_id:
            try:
                project = Project.objects.get(id=project_id)
                if not user.is_admin and project.created_by != user:
                    return Response({
                        'success': False,
                        'message': 'Permission denied'
                    }, status=status.HTTP_403_FORBIDDEN)
                
                tasks = Task.objects.filter(project=project)
                completed_tasks = tasks.filter(status='done').count()
                total_tasks = tasks.count()
                
                report_data = {
                    'project_id': project_id,
                    'project_name': project.name,
                    'total_tasks': total_tasks,
                    'completed_tasks': completed_tasks,
                    'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
                    'tasks_by_status': {
                        'todo': tasks.filter(status='todo').count(),
                        'in_progress': tasks.filter(status='in_progress').count(),
                        'done': completed_tasks,
                        'blocked': tasks.filter(status='blocked').count(),
                    }
                }
            except Project.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Project not found'
                }, status=status.HTTP_404_NOT_FOUND)
        else:
            # General reports
            if not user.is_admin:
                tasks = Task.objects.filter(assignee=user)
                projects = Project.objects.filter(created_by=user)
            else:
                tasks = Task.objects.all()
                projects = Project.objects.all()
            
            report_data = {
                'total_projects': projects.count(),
                'total_tasks': tasks.count(),
                'completed_tasks': tasks.filter(status='done').count(),
                'tasks_by_status': {
                    'todo': tasks.filter(status='todo').count(),
                    'in_progress': tasks.filter(status='in_progress').count(),
                    'done': tasks.filter(status='done').count(),
                    'blocked': tasks.filter(status='blocked').count(),
                }
            }
        
        return Response({
            'success': True,
            'data': report_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_report(request, user_id):
    try:
        user = request.user
        target_user_id = int(user_id)
        
        if not user.is_admin and user.id != target_user_id:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            target_user = User.objects.get(id=target_user_id)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'message': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        tasks = Task.objects.filter(assignee=target_user)
        time_entries = TimeEntry.objects.filter(user=target_user)
        total_hours = sum(entry.hours for entry in time_entries)
        
        report_data = {
            'user_id': target_user_id,
            'user_name': target_user.full_name,
            'user_email': target_user.email,
            'total_tasks': tasks.count(),
            'completed_tasks': tasks.filter(status='done').count(),
            'tasks_by_status': {
                'todo': tasks.filter(status='todo').count(),
                'in_progress': tasks.filter(status='in_progress').count(),
                'done': tasks.filter(status='done').count(),
                'blocked': tasks.filter(status='blocked').count(),
            },
            'total_hours_logged': total_hours,
            'total_time_entries': time_entries.count(),
            'total_points': target_user.total_points,
            'rank': target_user.rank
        }
        
        return Response({
            'success': True,
            'data': report_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

