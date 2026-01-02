from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import TimeEntry
from .serializers import TimeEntrySerializer
from accounts.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_logs_by_task(request, task_id):
    try:
        user = request.user
        time_entries = TimeEntry.objects.filter(task_id=task_id)
        
        if not user.is_admin:
            # Users can only see their own time entries or entries for tasks they're assigned to
            from .models import Task
            try:
                task = Task.objects.get(id=task_id)
                if task.assignee != user and task.created_by != user:
                    time_entries = time_entries.filter(user=user)
            except Task.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Task not found'
                }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = TimeEntrySerializer(time_entries, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_logs_by_user(request, user_id):
    try:
        user = request.user
        target_user_id = int(user_id)
        
        if not user.is_admin and user.id != target_user_id:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        time_entries = TimeEntry.objects.filter(user_id=target_user_id)
        serializer = TimeEntrySerializer(time_entries, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_my_logs(request):
    try:
        user = request.user
        time_entries = TimeEntry.objects.filter(user=user)
        serializer = TimeEntrySerializer(time_entries, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

