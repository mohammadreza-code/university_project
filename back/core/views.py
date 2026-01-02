from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.db import models
from .models import (
    Project, Task, Comment, TimeEntry, Notification,
    Achievement, Challenge, ChallengeSubmission
)
from .serializers import (
    ProjectSerializer, TaskSerializer, CommentSerializer,
    TimeEntrySerializer, NotificationSerializer,
    AchievementSerializer, ChallengeSerializer, ChallengeSubmissionSerializer
)
from accounts.models import User
from accounts.serializers import UserSerializer


def parse_filter_params(query_params, model_class):
    """Parse query parameters and convert them to proper Django filter kwargs."""
    where = query_params.dict()
    order_by = where.pop('orderBy', None)
    limit = where.pop('limit', None)
    
    # Convert string booleans to actual booleans
    filter_kwargs = {}
    for key, value in where.items():
        try:
            # Check if this field is a boolean field in the model
            if hasattr(model_class, '_meta'):
                try:
                    field = model_class._meta.get_field(key)
                    if isinstance(field, (models.BooleanField, models.NullBooleanField)):
                        if isinstance(value, str):
                            filter_kwargs[key] = value.lower() in ('true', '1', 'yes')
                        else:
                            filter_kwargs[key] = bool(value)
                    else:
                        filter_kwargs[key] = value
                except (models.FieldDoesNotExist, AttributeError):
                    # Field doesn't exist, try to convert if it looks like a boolean
                    if isinstance(value, str) and value.lower() in ('true', 'false'):
                        filter_kwargs[key] = value.lower() == 'true'
                    else:
                        filter_kwargs[key] = value
            else:
                filter_kwargs[key] = value
        except Exception:
            # If anything goes wrong, just use the value as-is
            filter_kwargs[key] = value
    
    return filter_kwargs, order_by, limit


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return User.objects.all()
        return User.objects.filter(id=user.id)
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-date_joined')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'User deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        where = request.query_params
        order_by = where.pop('orderBy', None)
        limit = where.pop('limit', None)
        
        if where:
            queryset = queryset.filter(**where)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Project.objects.all()
        return Project.objects.filter(
            Q(created_by=user) | Q(tasks__assignee=user)
        ).distinct()
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            project = serializer.save(created_by=request.user)
            return Response({
                'success': True,
                'data': ProjectSerializer(project).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Project deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Task.objects.all()
        return Task.objects.filter(
            Q(assignee=user) | Q(created_by=user) | Q(project__created_by=user)
        ).distinct()
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-updated_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        # Normalize incoming data - handle both camelCase and snake_case
        data = dict(request.data)
        
        # Convert camelCase to snake_case
        if 'projectId' in data:
            data['project_id'] = data.pop('projectId')
        if 'assigneeId' in data:
            data['assignee_id'] = data.pop('assigneeId')
        if 'estimateHours' in data:
            data['estimate_hours'] = data.pop('estimateHours')
        
        # Create serializer with normalized data
        serializer = self.get_serializer(data=data)
        
        if serializer.is_valid():
            task = serializer.save(created_by=request.user)
            return Response({
                'success': True,
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        
        # Return validation errors
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Task deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return Comment.objects.all()
        return Comment.objects.filter(
            Q(user=user) | Q(task__assignee=user) | Q(task__created_by=user)
        ).distinct()
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            comment = serializer.save(user=request.user)
            return Response({
                'success': True,
                'data': CommentSerializer(comment).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance.delete()
        return Response({
            'success': True,
            'message': 'Comment deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class TimeEntryViewSet(viewsets.ModelViewSet):
    queryset = TimeEntry.objects.all()
    serializer_class = TimeEntrySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return TimeEntry.objects.all()
        return TimeEntry.objects.filter(user=user)
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-date')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            time_entry = serializer.save(user=request.user)
            return Response({
                'success': True,
                'data': TimeEntrySerializer(time_entry).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance.delete()
        return Response({
            'success': True,
            'message': 'Time entry deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            notification = serializer.save(user=request.user)
            return Response({
                'success': True,
                'data': NotificationSerializer(notification).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Notification deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class AchievementViewSet(viewsets.ModelViewSet):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Achievement deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class ChallengeViewSet(viewsets.ModelViewSet):
    queryset = Challenge.objects.all()
    serializer_class = ChallengeSerializer
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        if not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance = self.get_object()
        instance.delete()
        return Response({
            'success': True,
            'message': 'Challenge deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })


class ChallengeSubmissionViewSet(viewsets.ModelViewSet):
    queryset = ChallengeSubmission.objects.all()
    serializer_class = ChallengeSubmissionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return ChallengeSubmission.objects.all()
        return ChallengeSubmission.objects.filter(user=user)
    
    def list(self, request):
        queryset = self.get_queryset()
        order_by = request.query_params.get('orderBy', '-created_at')
        if order_by:
            queryset = queryset.order_by(order_by)
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def retrieve(self, request, pk=None):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'success': True,
            'data': serializer.data
        })
    
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            submission = serializer.save(user=request.user)
            return Response({
                'success': True,
                'data': ChallengeSubmissionSerializer(submission).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def update(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data
            })
        return Response({
            'success': False,
            'message': 'Validation error',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):
        instance = self.get_object()
        if instance.user != request.user and not request.user.is_admin:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        instance.delete()
        return Response({
            'success': True,
            'message': 'Challenge submission deleted successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def filter(self, request):
        queryset = self.get_queryset()
        filter_kwargs, order_by, limit = parse_filter_params(request.query_params, self.queryset.model)
        
        if filter_kwargs:
            queryset = queryset.filter(**filter_kwargs)
        
        if order_by:
            queryset = queryset.order_by(order_by)
        
        if limit:
            queryset = queryset[:int(limit)]
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data
        })

