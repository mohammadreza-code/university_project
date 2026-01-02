from rest_framework import serializers
import json
from accounts.models import User
from accounts.serializers import UserSerializer
from .models import (
    Project, Task, Comment, TimeEntry, Notification,
    Achievement, Challenge, ChallengeSubmission
)


class ProjectSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    created_by_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Project
        fields = [
            'id', 'name', 'description', 'color', 'status',
            'created_at', 'updated_at', 'created_by', 'created_by_id'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TaskSerializer(serializers.ModelSerializer):
    project = ProjectSerializer(read_only=True)
    project_id = serializers.IntegerField(write_only=True)
    assignee = UserSerializer(read_only=True)
    assignee_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'project', 'project_id', 'assignee', 'assignee_id',
            'deadline', 'estimate_hours', 'labels', 'checklist',
            'created_at', 'updated_at', 'created_by'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']
    
    def validate_project_id(self, value):
        """Validate that project exists"""
        try:
            Project.objects.get(id=value)
        except Project.DoesNotExist:
            raise serializers.ValidationError('Project not found')
        return value
    
    def validate(self, attrs):
        # Set defaults
        if 'estimate_hours' not in attrs or attrs.get('estimate_hours') is None:
            attrs['estimate_hours'] = 0.0
        
        # Convert labels to JSON string
        labels = attrs.get('labels', [])
        if isinstance(labels, list):
            attrs['labels'] = json.dumps(labels)
        elif labels is None or labels == '':
            attrs['labels'] = '[]'
        
        # Convert checklist to JSON string
        checklist = attrs.get('checklist', [])
        if isinstance(checklist, list):
            attrs['checklist'] = json.dumps(checklist)
        elif checklist is None or checklist == '':
            attrs['checklist'] = '[]'
        
        return attrs
    
    def create(self, validated_data):
        project_id = validated_data.pop('project_id')
        assignee_id = validated_data.pop('assignee_id', None)
        
        project = Project.objects.get(id=project_id)
        
        task = Task.objects.create(
            project=project,
            assignee_id=assignee_id,
            **validated_data
        )
        return task
    
    def update(self, instance, validated_data):
        project_id = validated_data.pop('project_id', None)
        assignee_id = validated_data.pop('assignee_id', None)
        
        if project_id is not None:
            project = Project.objects.get(id=project_id)
            instance.project = project
        
        if assignee_id is not None:
            instance.assignee_id = assignee_id
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['project_id'] = instance.project_id
        representation['assignee_id'] = instance.assignee_id
        return representation


class CommentSerializer(serializers.ModelSerializer):
    task = TaskSerializer(read_only=True)
    task_id = serializers.IntegerField(write_only=True)
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Comment
        fields = [
            'id', 'task', 'task_id', 'user', 'user_id',
            'content', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TimeEntrySerializer(serializers.ModelSerializer):
    task = TaskSerializer(read_only=True)
    task_id = serializers.IntegerField(write_only=True)
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = TimeEntry
        fields = [
            'id', 'task', 'task_id', 'user', 'user_id',
            'hours', 'description', 'date', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    related_task = TaskSerializer(read_only=True)
    related_task_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    related_project = ProjectSerializer(read_only=True)
    related_project_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'user_id', 'type', 'title', 'message',
            'read', 'related_task', 'related_task_id',
            'related_project', 'related_project_id', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AchievementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Achievement
        fields = ['id', 'name', 'description', 'icon', 'points', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Challenge
        fields = [
            'id', 'title', 'description', 'points',
            'start_date', 'end_date', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ChallengeSubmissionSerializer(serializers.ModelSerializer):
    challenge = ChallengeSerializer(read_only=True)
    challenge_id = serializers.IntegerField(write_only=True)
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = ChallengeSubmission
        fields = [
            'id', 'challenge', 'challenge_id', 'user', 'user_id',
            'status', 'submission_data', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
