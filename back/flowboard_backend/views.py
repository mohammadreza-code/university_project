from django.http import JsonResponse

def root(request):
    return JsonResponse({
        'success': True,
        'message': 'FlowBoard API is running',
        'version': '2.0.0'
    })

