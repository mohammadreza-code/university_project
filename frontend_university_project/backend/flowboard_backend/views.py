from django.http import JsonResponse

def root(request):
    """Simple root endpoint to avoid 404 errors"""
    return JsonResponse({
        'message': 'FlowBoard API',
        'version': '1.0',
        'endpoints': '/api/'
    })

