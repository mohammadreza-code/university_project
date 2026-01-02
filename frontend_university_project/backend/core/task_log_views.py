from rest_framework.decorators import api_view, permission_classes
from rest_framework import permissions, status
from rest_framework.response import Response
from .models import TimeEntry
from accounts.models import User


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_logs_by_task(request, task_id):
    user = request.user
    
    # Check if user has access to this task
    from .models import Task
    try:
        task = Task.objects.get(id=task_id)
        if not user.is_admin and task.assignee != user:
            return Response({
                'success': False,
                'data': None,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
    except Task.DoesNotExist:
        return Response({
            'success': False,
            'data': None,
            'message': 'Task not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    logs = TimeEntry.objects.filter(task_id=task_id).order_by('-date')
    
    from .serializers import TimeEntrySerializer
    serializer = TimeEntrySerializer(logs, many=True)
    
    return Response({
        'success': True,
        'data': serializer.data,
        'message': ''
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_logs_by_user(request, user_id):
    user = request.user
    
    # Check permissions
    if not user.is_admin and str(user.id) != str(user_id):
        return Response({
            'success': False,
            'data': None,
            'message': 'Permission denied'
        }, status=status.HTTP_403_FORBIDDEN)
    
    logs = TimeEntry.objects.filter(user_id=user_id).order_by('-date')
    
    from .serializers import TimeEntrySerializer
    serializer = TimeEntrySerializer(logs, many=True)
    
    return Response({
        'success': True,
        'data': serializer.data,
        'message': ''
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_my_logs(request):
    logs = TimeEntry.objects.filter(user=request.user).order_by('-date')
    
    from .serializers import TimeEntrySerializer
    serializer = TimeEntrySerializer(logs, many=True)
    
    return Response({
        'success': True,
        'data': serializer.data,
        'message': ''
    })

