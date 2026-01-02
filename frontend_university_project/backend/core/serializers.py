from rest_framework import serializers
import json
from .models import (
    Project, Task, Comment, TimeEntry, Notification,
    Achievement, Challenge, ChallengeSubmission
)
from accounts.serializers import UserSerializer


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'color', 'status', 'created_at', 'updated_at', 'created_by']
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    def validate_name(self, value):
        """Validate that name is not empty"""
        if not value or not value.strip():
            raise serializers.ValidationError("Project name cannot be empty.")
        return value.strip()
    
    def validate_description(self, value):
        """Convert empty description to None"""
        if value and not value.strip():
            return None
        return value
    
    def to_representation(self, instance):
        """Ensure created_by is properly serialized"""
        data = super().to_representation(instance)
        if instance.created_by:
            data['created_by'] = {
                'id': instance.created_by.id,
                'email': instance.created_by.email,
                'full_name': instance.created_by.full_name,
                'role': instance.created_by.role
            }
        else:
            data['created_by'] = None
        return data
    
    def create(self, validated_data):
        """Create project with created_by from request context"""
        print(f"[ProjectSerializer] create() called")
        print(f"[ProjectSerializer] validated_data: {validated_data}")
        print(f"[ProjectSerializer] context: {self.context}")
        
        try:
            # Get created_by from context
            request = self.context.get('request')
            print(f"[ProjectSerializer] request: {request}")
            print(f"[ProjectSerializer] request.user: {request.user if request else 'None'}")
            
            if request and hasattr(request, 'user') and request.user:
                validated_data['created_by'] = request.user
                print(f"[ProjectSerializer] Set created_by to: {request.user} (ID: {request.user.id})")
            else:
                print(f"[ProjectSerializer] WARNING: No user found in request context!")
            
            # Create the project
            print(f"[ProjectSerializer] Creating project with data: {validated_data}")
            project = Project.objects.create(**validated_data)
            print(f"[ProjectSerializer] ✓ Project created: ID={project.id}, name={project.name}, created_by={project.created_by}")
            return project
        except Exception as e:
            print(f"[ProjectSerializer] ✗✗✗ ERROR in create(): {str(e)}")
            print(f"[ProjectSerializer] Exception type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            raise


class TaskSerializer(serializers.ModelSerializer):
    project_id = serializers.IntegerField(write_only=True, required=False)
    assignee_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    updated_date = serializers.DateTimeField(source='updated_at', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority', 'project_id',
            'assignee_id', 'deadline', 'estimate_hours', 'labels', 'checklist',
            'created_at', 'updated_at', 'updated_date', 'created_by'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'updated_date', 'created_by']
    
    def create(self, validated_data):
        project_id = validated_data.pop('project_id', None)
        assignee_id = validated_data.pop('assignee_id', None)
        
        if project_id:
            validated_data['project'] = Project.objects.get(id=project_id)
        if assignee_id:
            from accounts.models import User
            assignee = User.objects.get(id=assignee_id)
            request_user = self.context['request'].user
            # Allow assigning to members OR to admin themselves
            if assignee.role != 'member' and assignee.id != request_user.id:
                raise serializers.ValidationError({
                    'assignee_id': "Tasks can only be assigned to users with 'member' role, or to yourself if you are an admin"
                })
            validated_data['assignee'] = assignee
        
        # Set created_by from request user
        validated_data['created_by'] = self.context['request'].user
        
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        project_id = validated_data.pop('project_id', None)
        assignee_id = validated_data.pop('assignee_id', None)
        
        if project_id:
            instance.project = Project.objects.get(id=project_id)
        if assignee_id is not None:
            if assignee_id:
                from accounts.models import User
                assignee = User.objects.get(id=assignee_id)
                request_user = self.context['request'].user
                # Allow assigning to members OR to admin themselves
                if assignee.role != 'member' and assignee.id != request_user.id:
                    raise serializers.ValidationError({
                        'assignee_id': "Tasks can only be assigned to users with 'member' role, or to yourself if you are an admin"
                    })
                instance.assignee = assignee
            else:
                instance.assignee = None
        
        return super().update(instance, validated_data)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['project_id'] = instance.project.id if instance.project else None
        data['assignee_id'] = instance.assignee.id if instance.assignee else None
        data['updated_date'] = instance.updated_at.isoformat() if instance.updated_at else None
        # Also add updated_at for consistency
        data['updated_at'] = instance.updated_at.isoformat() if instance.updated_at else None
        # Include created_by information
        if instance.created_by:
            data['created_by'] = {
                'id': instance.created_by.id,
                'email': instance.created_by.email,
                'full_name': instance.created_by.full_name,
                'role': instance.created_by.role
            }
        else:
            data['created_by'] = None
        # Parse JSON fields
        try:
            data['labels'] = json.loads(instance.labels) if instance.labels and instance.labels != '[]' else []
        except:
            data['labels'] = []
        try:
            data['checklist'] = json.loads(instance.checklist) if instance.checklist and instance.checklist != '[]' else []
        except:
            data['checklist'] = []
        return data
    
    def to_internal_value(self, data):
        # Convert JSON fields to strings before validation
        internal_data = data.copy()
        # Handle camelCase assigneeId -> assignee_id
        if 'assigneeId' in internal_data and 'assignee_id' not in internal_data:
            internal_data['assignee_id'] = internal_data.pop('assigneeId')
        # Handle camelCase projectId -> project_id
        if 'projectId' in internal_data and 'project_id' not in internal_data:
            internal_data['project_id'] = internal_data.pop('projectId')
        # Handle camelCase estimateHours -> estimate_hours
        if 'estimateHours' in internal_data and 'estimate_hours' not in internal_data:
            internal_data['estimate_hours'] = internal_data.pop('estimateHours')
        if 'labels' in internal_data:
            if isinstance(internal_data['labels'], (list, dict)):
                internal_data['labels'] = json.dumps(internal_data['labels'])
            elif not isinstance(internal_data['labels'], str):
                internal_data['labels'] = '[]'
        if 'checklist' in internal_data:
            if isinstance(internal_data['checklist'], (list, dict)):
                internal_data['checklist'] = json.dumps(internal_data['checklist'])
            elif not isinstance(internal_data['checklist'], str):
                internal_data['checklist'] = '[]'
        return super().to_internal_value(internal_data)


class CommentSerializer(serializers.ModelSerializer):
    task_id = serializers.IntegerField(write_only=True)
    created_date = serializers.DateTimeField(source='created_at', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'task_id', 'user', 'content', 'created_at', 'created_date']
        read_only_fields = ['id', 'user', 'created_at']
    
    def create(self, validated_data):
        task_id = validated_data.pop('task_id')
        validated_data['task'] = Task.objects.get(id=task_id)
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['task_id'] = instance.task.id
        return data


class TimeEntrySerializer(serializers.ModelSerializer):
    task_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = TimeEntry
        fields = ['id', 'task_id', 'user', 'hours', 'description', 'date', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
    
    def create(self, validated_data):
        task_id = validated_data.pop('task_id')
        validated_data['task'] = Task.objects.get(id=task_id)
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['task_id'] = instance.task.id
        return data


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'type', 'title', 'message', 'read',
            'related_task', 'related_project', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Add created_date for backward compatibility
        data['created_date'] = instance.created_at.isoformat() if instance.created_at else None
        return data


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ['id', 'name', 'description', 'icon', 'points', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Challenge
        fields = ['id', 'title', 'description', 'points', 'start_date', 'end_date', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChallengeSubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChallengeSubmission
        fields = ['id', 'challenge', 'user', 'status', 'submission_data', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Parse JSON field
        try:
            data['submission_data'] = json.loads(instance.submission_data) if instance.submission_data else {}
        except:
            data['submission_data'] = {}
        return data
    
    def to_internal_value(self, data):
        # Convert JSON field to string
        if 'submission_data' in data and isinstance(data['submission_data'], (list, dict)):
            data['submission_data'] = json.dumps(data['submission_data'])
        return super().to_internal_value(data)

