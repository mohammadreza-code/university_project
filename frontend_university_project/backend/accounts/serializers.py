from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import User


def simple_password_validator(value):
    """Simple password validator that only checks minimum length"""
    if len(value) < 6:
        raise DjangoValidationError("Password must be at least 6 characters long.")


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'role', 'language', 'theme',
            'total_points', 'rank', 'job_role', 'avatar_url',
            'notifications_enabled', 'sound_enabled', 'date_joined'
        ]
        read_only_fields = ['id', 'date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    password2 = serializers.CharField(write_only=True, required=True, min_length=6)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES, default='member', required=False)
    
    class Meta:
        model = User
        fields = ['email', 'password', 'password2', 'full_name', 'role']
    
    def validate_email(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Email is required.")
        return value.lower().strip()
    
    def validate_full_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Full name is required.")
        return value.strip()
    
    def validate_password(self, value):
        """Validate password - simplified for now to avoid strict Django validators"""
        if not value:
            raise serializers.ValidationError("Password is required.")
        if len(value) < 6:
            raise serializers.ValidationError("Password must be at least 6 characters long.")
        # For development, we'll use simple validation
        # In production, you might want to enable Django's validators
        # try:
        #     validate_password(value)
        # except DjangoValidationError as e:
        #     error_messages = []
        #     for error in e.messages:
        #         error_messages.append(error)
        #     raise serializers.ValidationError(error_messages[0] if len(error_messages) == 1 else error_messages)
        return value
    
    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password2'):
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        # Remove password2 as it's only for validation
        validated_data.pop('password2', None)
        
        # Extract password separately as create_user expects it as a parameter
        password = validated_data.pop('password')
        
        # Extract email and full_name
        email = validated_data.pop('email')
        full_name = validated_data.pop('full_name')
        
        # Role and other fields will be in validated_data (extra_fields)
        # If role is not provided, default to 'member'
        role = validated_data.pop('role', 'member')
        
        # Ensure role is valid
        if role not in [choice[0] for choice in User.ROLE_CHOICES]:
            role = 'member'
        
        # Create user with role explicitly set
        user = User.objects.create_user(
            email=email,
            password=password,
            full_name=full_name,
            role=role,
            **validated_data  # Any other extra fields
        )
        
        # Refresh from database to ensure role is saved
        user.refresh_from_db()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

