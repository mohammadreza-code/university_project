from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import Task
from .serializers import TaskSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def transition_task_status(request):
    try:
        task_id = request.data.get('taskId')
        new_status = request.data.get('status')
        
        if not task_id or not new_status:
            return Response({
                'success': False,
                'message': 'taskId and status are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Task not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check permissions
        user = request.user
        if not user.is_admin and task.assignee != user and task.created_by != user:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Validate status
        valid_statuses = [choice[0] for choice in Task.STATUS_CHOICES]
        if new_status not in valid_statuses:
            return Response({
                'success': False,
                'message': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status
        task.status = new_status
        task.save()
        
        serializer = TaskSerializer(task)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Task status updated successfully'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_report(request):
    try:
        user_id = request.data.get('user_id')
        language = request.data.get('language', 'en')
        
        if not user_id:
            return Response({
                'success': False,
                'message': 'user_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        if not user.is_admin and user.id != int(user_id):
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Placeholder for report generation
        # In a real implementation, this would generate a PDF or Excel file
        report_data = {
            'user_id': user_id,
            'language': language,
            'generated_at': str(timezone.now()),
            'message': 'Report generation not yet implemented'
        }
        
        return Response({
            'success': True,
            'data': report_data,
            'message': 'Report generated successfully'
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

