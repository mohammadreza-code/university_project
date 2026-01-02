"""
URL configuration for flowboard_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from accounts import views as auth_views
from core import views as core_views
from core import function_views
from core import report_views
from core import task_log_views
from chatbot import views as chatbot_views
from . import views as root_views

router = DefaultRouter()
router.register(r'users', core_views.UserViewSet, basename='user')
router.register(r'projects', core_views.ProjectViewSet, basename='project')
router.register(r'tasks', core_views.TaskViewSet, basename='task')
router.register(r'comments', core_views.CommentViewSet, basename='comment')
router.register(r'time-entries', core_views.TimeEntryViewSet, basename='timeentry')
router.register(r'notifications', core_views.NotificationViewSet, basename='notification')
router.register(r'achievements', core_views.AchievementViewSet, basename='achievement')
router.register(r'challenges', core_views.ChallengeViewSet, basename='challenge')
router.register(r'challenge-submissions', core_views.ChallengeSubmissionViewSet, basename='challengesubmission')

urlpatterns = [
    path('', root_views.root, name='root'),
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    
    # Auth endpoints
    path('api/auth/register', auth_views.register, name='register'),
    path('api/auth/login', auth_views.login, name='login'),
    path('api/auth/me', auth_views.me, name='me'),
    path('api/auth/forgot-password', auth_views.forgot_password, name='forgot_password'),
    path('api/auth/reset-password', auth_views.reset_password, name='reset_password'),
    path('api/auth/token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Function endpoints
    path('api/functions/transition-task-status', function_views.transition_task_status, name='transition_task_status'),
    path('api/functions/generate-report', function_views.generate_report, name='generate_report'),
    
    # Chatbot endpoints
    path('api/chatbot/message', chatbot_views.send_message, name='chatbot_message'),
    path('api/chatbot/history/<int:user_id>', chatbot_views.get_history, name='chatbot_history'),
    
    # Reports endpoints
    path('api/reports', report_views.get_reports, name='reports'),
    path('api/reports/user/<int:user_id>', report_views.get_user_report, name='user_report'),
    
    # Task logs endpoints
    path('api/task-logs/task/<int:task_id>', task_log_views.get_logs_by_task, name='task_logs_by_task'),
    path('api/task-logs/user/<int:user_id>', task_log_views.get_logs_by_user, name='task_logs_by_user'),
    path('api/task-logs/my-logs', task_log_views.get_my_logs, name='my_logs'),
]
