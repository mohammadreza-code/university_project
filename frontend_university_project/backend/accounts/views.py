from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import User
from .serializers import UserSerializer, RegisterSerializer, LoginSerializer


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    import logging
    import sys
    
    # Configure logging to print to console
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    logger = logging.getLogger(__name__)
    
    # Log incoming data for debugging (without passwords)
    log_data = {k: v if k not in ['password', 'password2'] else '***' for k, v in request.data.items()}
    print(f"[REGISTER] Registration attempt with data: {log_data}")
    logger.info(f"Registration attempt with data: {log_data}")
    
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        try:
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            print(f"[REGISTER] User registered successfully: {user.email}")
            logger.info(f"User registered successfully: {user.email}")
            return Response({
                'success': True,
                'data': {
                    'token': str(refresh.access_token),
                    'refresh': str(refresh),
                    'user': UserSerializer(user).data
                },
                'message': 'User registered successfully'
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            import traceback
            error_trace = traceback.format_exc()
            print(f"[REGISTER ERROR] Error creating user: {str(e)}")
            print(f"[REGISTER ERROR] Traceback: {error_trace}")
            logger.error(f"Error creating user: {str(e)}")
            logger.error(error_trace)
            return Response({
                'success': False,
                'data': None,
                'message': f'Error creating user: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # Log validation errors
    print(f"[REGISTER ERROR] Validation errors: {serializer.errors}")
    logger.warning(f"Validation errors: {serializer.errors}")
    return Response({
        'success': False,
        'data': None,
        'message': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        
        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                refresh = RefreshToken.for_user(user)
                return Response({
                    'success': True,
                    'data': {
                        'token': str(refresh.access_token),
                        'refresh': str(refresh),
                        'user': UserSerializer(user).data
                    },
                    'message': 'Login successful'
                })
            else:
                return Response({
                    'success': False,
                    'data': None,
                    'message': 'Invalid credentials'
                }, status=status.HTTP_401_UNAUTHORIZED)
        except User.DoesNotExist:
            return Response({
                'success': False,
                'data': None,
                'message': 'Invalid credentials'
            }, status=status.HTTP_401_UNAUTHORIZED)
    
    return Response({
        'success': False,
        'data': None,
        'message': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT'])
@permission_classes([permissions.IsAuthenticated])
def me(request):
    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': ''
        })
    elif request.method == 'PUT':
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Profile updated successfully'
            })
        return Response({
            'success': False,
            'data': None,
            'message': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def forgot_password(request):
    # Placeholder for forgot password functionality
    email = request.data.get('email')
    if email:
        return Response({
            'success': True,
            'data': None,
            'message': 'Password reset email sent (not implemented)'
        })
    return Response({
        'success': False,
        'data': None,
        'message': 'Email is required'
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def reset_password(request):
    # Placeholder for reset password functionality
    return Response({
        'success': True,
        'data': None,
        'message': 'Password reset successful (not implemented)'
    })
