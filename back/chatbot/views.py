from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import json
import httpx
from .models import ChatHistory


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    try:
        message = request.data.get('message')
        context = request.data.get('context', {})
        
        if not message:
            return Response({
                'success': False,
                'message': 'Message is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if API key is configured
        api_key = settings.METIS_AI_API_KEY or settings.OPENAI_API_KEY
        if not api_key:
            return Response({
                'success': False,
                'message': 'Metis AI API key not configured. Please set METIS_AI_API_KEY in .env file.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Build system prompt with context
        system_prompt = """You are a helpful assistant for a project management system called FlowBoard.
You help users manage their tasks, projects, and provide insights about their work.
Be concise, helpful, and professional."""
        
        if context:
            context_str = json.dumps(context, indent=2)
            system_prompt += f"\n\nUser context:\n{context_str}"
        
        # Prepare request to Metis AI
        base_url = settings.METIS_AI_BASE_URL
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': message}
            ],
            'temperature': 0.7,
            'max_tokens': 500
        }
        
        # Make request to Metis AI
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f'{base_url}/chat/completions',
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                result = response.json()
                
                # Extract response text
                assistant_message = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                
                if not assistant_message:
                    return Response({
                        'success': False,
                        'message': 'No response from AI service'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
                # Save to chat history
                ChatHistory.objects.create(
                    user=request.user,
                    message=message,
                    response=assistant_message,
                    context=json.dumps(context)
                )
                
                return Response({
                    'success': True,
                    'data': {
                        'message': assistant_message,
                        'context': context
                    }
                }, status=status.HTTP_200_OK)
        except httpx.HTTPError as e:
            return Response({
                'success': False,
                'message': f'Error communicating with AI service: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_history(request, user_id):
    try:
        user = request.user
        target_user_id = int(user_id)
        
        if not user.is_admin and user.id != target_user_id:
            return Response({
                'success': False,
                'message': 'Permission denied'
            }, status=status.HTTP_403_FORBIDDEN)
        
        chat_history = ChatHistory.objects.filter(user_id=target_user_id).order_by('-created_at')[:50]
        
        history_data = []
        for chat in chat_history:
            try:
                context = json.loads(chat.context) if chat.context else {}
            except:
                context = {}
            
            history_data.append({
                'id': chat.id,
                'message': chat.message,
                'response': chat.response,
                'context': context,
                'created_at': chat.created_at.isoformat()
            })
        
        return Response({
            'success': True,
            'data': history_data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'success': False,
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

