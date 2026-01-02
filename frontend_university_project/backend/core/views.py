from rest_framework import viewsets, status, permissions, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from django.db import transaction
from .models import (
    Project, Task, Comment, TimeEntry, Notification,
    Achievement, Challenge, ChallengeSubmission
)
from .serializers import (
    ProjectSerializer, TaskSerializer, CommentSerializer, TimeEntrySerializer,
    NotificationSerializer, AchievementSerializer, ChallengeSerializer,
    ChallengeSubmissionSerializer
)
from accounts.models import User
from accounts.serializers import UserSerializer


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            # Check if this is a request to get users for task assignment
            role_filter = self.request.query_params.get('role')
            if role_filter == 'member':
                # Return only users with member role for task assignment
                return User.objects.filter(role='member')
            return User.objects.all()
        # Members can only see themselves
        return User.objects.filter(id=user.id)


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Project.objects.all()
        # Members can see all projects (they can view but may not be able to edit all)
        # This ensures they can see projects even if they don't have tasks assigned yet
        return Project.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def perform_create(self, serializer):
        """Save project - created_by is set in serializer.create() from request context"""
        print(f"[ProjectViewSet] perform_create called")
        print(f"[ProjectViewSet] User: {self.request.user} (ID: {self.request.user.id if self.request.user else 'None'})")
        print(f"[ProjectViewSet] serializer.validated_data: {serializer.validated_data}")
        
        try:
            # Save the project - created_by will be set in serializer.create() from context
            project = serializer.save()
            
            print(f"[ProjectViewSet] serializer.save() returned project: {project}")
            print(f"[ProjectViewSet] project.id: {project.id if project else 'None'}")
            
            # Verify the project was saved to database
            if project and project.id:
                # Force database refresh
                project.refresh_from_db()
                print(f"[ProjectViewSet] ✓ Project created successfully with ID: {project.id}")
                print(f"[ProjectViewSet] ✓ Project name: {project.name}")
                print(f"[ProjectViewSet] ✓ Project status: {project.status}")
                print(f"[ProjectViewSet] ✓ Project color: {project.color}")
                print(f"[ProjectViewSet] ✓ Project created_by: {project.created_by} (ID: {project.created_by.id if project.created_by else 'None'})")
                
                # Double-check it exists in database by querying
                try:
                    saved_project = Project.objects.get(id=project.id)
                    print(f"[ProjectViewSet] ✓✓ Verified: Project {saved_project.id} - '{saved_project.name}' exists in database")
                except Project.DoesNotExist:
                    print(f"[ProjectViewSet] ✗✗ ERROR: Project {project.id} was created but not found in database!")
            else:
                print("[ProjectViewSet] ✗ WARNING: Project was created but has no ID!")
        except Exception as e:
            print(f"[ProjectViewSet] ✗✗✗ ERROR in perform_create: {str(e)}")
            import traceback
            traceback.print_exc()
            raise
    
    def create(self, request, *args, **kwargs):
        """Override create to ensure proper error handling and database save"""
        print(f"\n{'='*60}")
        print(f"[ProjectViewSet] ===== CREATE PROJECT REQUEST =====")
        print(f"[ProjectViewSet] Data: {request.data}")
        print(f"[ProjectViewSet] User: {request.user} (ID: {request.user.id if request.user else 'None'})")
        print(f"[ProjectViewSet] User authenticated: {request.user.is_authenticated if hasattr(request.user, 'is_authenticated') else 'Unknown'}")
        print(f"{'='*60}\n")
        
        try:
            serializer = self.get_serializer(data=request.data)
            print(f"[ProjectViewSet] Serializer created, validating...")
            serializer.is_valid(raise_exception=True)
            print(f"[ProjectViewSet] ✓ Serializer is valid")
            print(f"[ProjectViewSet] validated_data: {serializer.validated_data}")
            print(f"[ProjectViewSet] Serializer context: {serializer.context}")
            
            # perform_create will handle the actual saving with created_by
            self.perform_create(serializer)
            
            # Get the created instance from serializer
            project = serializer.instance
            print(f"\n[ProjectViewSet] Project instance: {project}")
            print(f"[ProjectViewSet] Project ID: {project.id if project else 'None'}")
            
            # Verify it was saved to database
            if project and project.id:
                try:
                    db_check = Project.objects.get(id=project.id)
                    print(f"[ProjectViewSet] ✓✓✓ Verified: Project {db_check.id} - '{db_check.name}' exists in database")
                except Project.DoesNotExist:
                    print(f"[ProjectViewSet] ✗✗✗ ERROR: Project {project.id} not found in database!")
            
            headers = self.get_success_headers(serializer.data)
            print(f"[ProjectViewSet] ✓✓✓ Returning success response\n")
            # Return standard DRF response
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except serializers.ValidationError as e:
            print(f"\n[ProjectViewSet] ✗✗✗ VALIDATION ERROR: {e}")
            import traceback
            traceback.print_exc()
            return Response(
                e.detail if hasattr(e, 'detail') else {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            print(f"\n[ProjectViewSet] ✗✗✗ EXCEPTION: {e}")
            print(f"[ProjectViewSet] Exception type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': f'Error creating project: {str(e)}', 'detail': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Task.objects.all()
        # Members can see all tasks (they can view but may not be able to edit all)
        # This ensures they can see tasks created by admins/managers
        return Task.objects.all()
    
    def perform_create(self, serializer):
        # Validation is now handled in serializer
        # Admin can assign tasks to members or to themselves
        serializer.save(created_by=self.request.user)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        
        # Apply filters from query params
        project_id = request.query_params.get('project_id')
        if project_id:
            queryset = queryset.filter(project_id=project_id)
        
        assignee_id = request.query_params.get('assignee_id')
        if assignee_id:
            queryset = queryset.filter(assignee_id=assignee_id)
        
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        priority = request.query_params.get('priority')
        if priority:
            queryset = queryset.filter(priority=priority)
        
        # Ordering - convert updated_date to updated_at
        order_by = request.query_params.get('orderBy', '-updated_at')
        if 'updated_date' in order_by:
            order_by = order_by.replace('updated_date', 'updated_at')
        
        if order_by.startswith('-'):
            queryset = queryset.order_by(order_by)
        else:
            queryset = queryset.order_by(f'-{order_by}')
        
        # Limit
        limit = request.query_params.get('limit')
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': ''
        })


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        task_id = self.request.query_params.get('task_id')
        if task_id:
            return Comment.objects.filter(task_id=task_id)
        return Comment.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = Comment.objects.all()
        
        task_id = request.query_params.get('task_id')
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        
        # Ordering - convert created_date to created_at
        order_by = request.query_params.get('orderBy', '-created_at')
        if 'created_date' in order_by:
            order_by = order_by.replace('created_date', 'created_at')
        
        if order_by.startswith('-'):
            queryset = queryset.order_by(order_by)
        else:
            queryset = queryset.order_by(f'-{order_by}')
        
        limit = request.query_params.get('limit')
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': ''
        })


class TimeEntryViewSet(viewsets.ModelViewSet):
    serializer_class = TimeEntrySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return TimeEntry.objects.all()
        return TimeEntry.objects.filter(user=user)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        
        task_id = request.query_params.get('task_id')
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        
        user_id = request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Ordering - convert created_date to date for TimeEntry
        order_by = request.query_params.get('orderBy', '-date')
        if 'created_date' in order_by:
            order_by = order_by.replace('created_date', 'date')
        
        if order_by.startswith('-'):
            queryset = queryset.order_by(order_by)
        else:
            queryset = queryset.order_by(f'-{order_by}')
        
        limit = request.query_params.get('limit')
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': ''
        })


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        
        # Handle user_id filter
        user_id = request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Handle read filter (support both 'read' and 'is_read')
        read = request.query_params.get('read') or request.query_params.get('is_read')
        if read is not None:
            queryset = queryset.filter(read=read.lower() == 'true')
        
        # Handle orderBy - convert created_date to created_at
        order_by = request.query_params.get('orderBy', '-created_at')
        if 'created_date' in order_by:
            order_by = order_by.replace('created_date', 'created_at')
        
        if order_by.startswith('-'):
            queryset = queryset.order_by(order_by)
        else:
            queryset = queryset.order_by(f'-{order_by}')
        
        limit = request.query_params.get('limit')
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': ''
        })


class AchievementViewSet(viewsets.ModelViewSet):
    serializer_class = AchievementSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Achievement.objects.all()


class ChallengeViewSet(viewsets.ModelViewSet):
    serializer_class = ChallengeSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Challenge.objects.all()


class ChallengeSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = ChallengeSubmissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return ChallengeSubmission.objects.all()
        return ChallengeSubmission.objects.filter(user=user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
