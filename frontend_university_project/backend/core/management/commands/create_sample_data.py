"""
Management command to create sample data for the project management system.
Run with: python manage.py create_sample_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from core.models import Project, Task, Comment, TimeEntry, Challenge
import json


class Command(BaseCommand):
    help = 'Creates sample projects, tasks, time entries, comments, and challenges'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample data...'))
        
        # Get or create admin user
        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'full_name': 'Admin User',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {admin_user.email}'))
        else:
            self.stdout.write(self.style.WARNING(f'Admin user already exists: {admin_user.email}'))
        
        # Get or create member users
        member1, created = User.objects.get_or_create(
            email='member1@example.com',
            defaults={
                'full_name': 'Member One',
                'role': 'member',
            }
        )
        if created:
            member1.set_password('member123')
            member1.save()
            self.stdout.write(self.style.SUCCESS(f'Created member user: {member1.email}'))
        
        member2, created = User.objects.get_or_create(
            email='member2@example.com',
            defaults={
                'full_name': 'Member Two',
                'role': 'member',
            }
        )
        if created:
            member2.set_password('member123')
            member2.save()
            self.stdout.write(self.style.SUCCESS(f'Created member user: {member2.email}'))
        
        member3, created = User.objects.get_or_create(
            email='member3@example.com',
            defaults={
                'full_name': 'Member Three',
                'role': 'member',
            }
        )
        if created:
            member3.set_password('member123')
            member3.save()
            self.stdout.write(self.style.SUCCESS(f'Created member user: {member3.email}'))
        
        # Create Projects
        project1, created = Project.objects.get_or_create(
            name='Frontend Development',
            defaults={
                'description': 'Development of the frontend application using React and TypeScript',
                'color': '#3B82F6',
                'status': 'active',
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created project: {project1.name}'))
        
        project2, created = Project.objects.get_or_create(
            name='Backend API',
            defaults={
                'description': 'RESTful API development with Django and PostgreSQL',
                'color': '#10B981',
                'status': 'active',
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created project: {project2.name}'))
        
        project3, created = Project.objects.get_or_create(
            name='Mobile App',
            defaults={
                'description': 'Mobile application development for iOS and Android',
                'color': '#F59E0B',
                'status': 'active',
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created project: {project3.name}'))
        
        project4, created = Project.objects.get_or_create(
            name='DevOps & Deployment',
            defaults={
                'description': 'CI/CD pipeline setup and cloud deployment',
                'color': '#8B5CF6',
                'status': 'active',
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created project: {project4.name}'))
        
        # Create Tasks for Project 1
        task1, created = Task.objects.get_or_create(
            title='Setup React Project',
            project=project1,
            defaults={
                'description': 'Initialize React project with Vite and configure TypeScript',
                'status': 'done',
                'priority': 'high',
                'assignee': member1,
                'deadline': timezone.now() - timedelta(days=5),
                'estimate_hours': 4.0,
                'labels': json.dumps(['setup', 'frontend']),
                'checklist': json.dumps([{'text': 'Install dependencies', 'checked': True}, {'text': 'Configure TypeScript', 'checked': True}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task1.title}'))
        
        task2, created = Task.objects.get_or_create(
            title='Design UI Components',
            project=project1,
            defaults={
                'description': 'Create reusable UI components library',
                'status': 'in_progress',
                'priority': 'high',
                'assignee': member1,
                'deadline': timezone.now() + timedelta(days=3),
                'estimate_hours': 8.0,
                'labels': json.dumps(['design', 'components']),
                'checklist': json.dumps([{'text': 'Button component', 'checked': True}, {'text': 'Input component', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task2.title}'))
        
        task3, created = Task.objects.get_or_create(
            title='Implement Authentication',
            project=project1,
            defaults={
                'description': 'Add login and registration functionality',
                'status': 'todo',
                'priority': 'medium',
                'assignee': member2,
                'deadline': timezone.now() + timedelta(days=7),
                'estimate_hours': 6.0,
                'labels': json.dumps(['auth', 'security']),
                'checklist': json.dumps([{'text': 'Login form', 'checked': False}, {'text': 'Register form', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task3.title}'))
        
        # Create Tasks for Project 2
        task4, created = Task.objects.get_or_create(
            title='Setup Django Project',
            project=project2,
            defaults={
                'description': 'Initialize Django project and configure database',
                'status': 'done',
                'priority': 'high',
                'assignee': member2,
                'deadline': timezone.now() - timedelta(days=10),
                'estimate_hours': 3.0,
                'labels': json.dumps(['setup', 'backend']),
                'checklist': json.dumps([{'text': 'Install Django', 'checked': True}, {'text': 'Configure database', 'checked': True}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task4.title}'))
        
        task5, created = Task.objects.get_or_create(
            title='Create REST API Endpoints',
            project=project2,
            defaults={
                'description': 'Implement CRUD operations for projects and tasks',
                'status': 'in_progress',
                'priority': 'high',
                'assignee': member2,
                'deadline': timezone.now() + timedelta(days=5),
                'estimate_hours': 12.0,
                'labels': json.dumps(['api', 'rest']),
                'checklist': json.dumps([{'text': 'Project endpoints', 'checked': True}, {'text': 'Task endpoints', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task5.title}'))
        
        task6, created = Task.objects.get_or_create(
            title='Add Authentication Middleware',
            project=project2,
            defaults={
                'description': 'Implement JWT authentication for API',
                'status': 'todo',
                'priority': 'medium',
                'assignee': member3,
                'deadline': timezone.now() + timedelta(days=8),
                'estimate_hours': 5.0,
                'labels': json.dumps(['auth', 'jwt']),
                'checklist': json.dumps([{'text': 'Token generation', 'checked': False}, {'text': 'Token validation', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task6.title}'))
        
        # Create Tasks for Project 3
        task7, created = Task.objects.get_or_create(
            title='Setup React Native Project',
            project=project3,
            defaults={
                'description': 'Initialize React Native project structure',
                'status': 'todo',
                'priority': 'medium',
                'assignee': member1,
                'deadline': timezone.now() + timedelta(days=10),
                'estimate_hours': 4.0,
                'labels': json.dumps(['mobile', 'setup']),
                'checklist': json.dumps([{'text': 'Install React Native CLI', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task7.title}'))
        
        task8, created = Task.objects.get_or_create(
            title='Design Mobile UI',
            project=project3,
            defaults={
                'description': 'Create mobile app UI/UX designs',
                'status': 'in_progress',
                'priority': 'high',
                'assignee': member3,
                'deadline': timezone.now() + timedelta(days=6),
                'estimate_hours': 10.0,
                'labels': json.dumps(['design', 'mobile']),
                'checklist': json.dumps([{'text': 'Home screen', 'checked': True}, {'text': 'Profile screen', 'checked': False}]),
                'created_by': admin_user,
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created task: {task8.title}'))
        
        # Create Comments
        if task1:
            comment1, created = Comment.objects.get_or_create(
                task=task1,
                user=member1,
                defaults={
                    'content': 'Completed the React setup successfully. All dependencies installed.',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created comment on task: {task1.title}'))
        
        if task2:
            comment2, created = Comment.objects.get_or_create(
                task=task2,
                user=member1,
                defaults={
                    'content': 'Working on the Button component. Almost done with the styling.',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created comment on task: {task2.title}'))
        
        if task5:
            comment3, created = Comment.objects.get_or_create(
                task=task5,
                user=member2,
                defaults={
                    'content': 'Project endpoints are working. Starting on task endpoints now.',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created comment on task: {task5.title}'))
        
        # Create Time Entries
        if task1:
            time_entry1, created = TimeEntry.objects.get_or_create(
                task=task1,
                user=member1,
                date=timezone.now().date() - timedelta(days=5),
                defaults={
                    'hours': 4.0,
                    'description': 'Setup React project and configured TypeScript',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created time entry for task: {task1.title}'))
        
        if task2:
            time_entry2, created = TimeEntry.objects.get_or_create(
                task=task2,
                user=member1,
                date=timezone.now().date() - timedelta(days=2),
                defaults={
                    'hours': 3.5,
                    'description': 'Worked on UI components design',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created time entry for task: {task2.title}'))
        
        if task5:
            time_entry3, created = TimeEntry.objects.get_or_create(
                task=task5,
                user=member2,
                date=timezone.now().date() - timedelta(days=1),
                defaults={
                    'hours': 6.0,
                    'description': 'Implemented project CRUD endpoints',
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created time entry for task: {task5.title}'))
        
        # Create Challenges
        challenge1, created = Challenge.objects.get_or_create(
            title='Complete 10 Tasks This Week',
            defaults={
                'description': 'Complete at least 10 tasks by the end of the week to earn bonus points',
                'points': 100,
                'start_date': timezone.now() - timedelta(days=2),
                'end_date': timezone.now() + timedelta(days=5),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created challenge: {challenge1.title}'))
        
        challenge2, created = Challenge.objects.get_or_create(
            title='Zero Overdue Tasks',
            defaults={
                'description': 'Keep all your assigned tasks up to date with no overdue items',
                'points': 50,
                'start_date': timezone.now(),
                'end_date': timezone.now() + timedelta(days=7),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created challenge: {challenge2.title}'))
        
        challenge3, created = Challenge.objects.get_or_create(
            title='Team Collaboration',
            defaults={
                'description': 'Add comments to at least 5 different tasks this month',
                'points': 75,
                'start_date': timezone.now() - timedelta(days=5),
                'end_date': timezone.now() + timedelta(days=25),
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created challenge: {challenge3.title}'))
        
        self.stdout.write(self.style.SUCCESS('\nSample data created successfully!'))
        self.stdout.write(self.style.SUCCESS(f'  - Projects: {Project.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Tasks: {Task.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Comments: {Comment.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Time Entries: {TimeEntry.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Challenges: {Challenge.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - Users: {User.objects.count()}'))

