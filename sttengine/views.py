from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

# Create your views here.
def index(request):
    return render(request, 'sttengine/index.html', {'context': 'Greetings'})

@csrf_exempt
@require_http_methods(["POST"]) 
def transcription(request):
    uploaded_file = request.FILES.get('file') or request.FILES.get('audio')
    if not uploaded_file:
        return JsonResponse({'error': 'No file uploaded. Use form field name "file".'}, status=400)

    save_dir = os.path.join('uploads', 'audio')
    save_path = default_storage.save(os.path.join(save_dir, uploaded_file.name), ContentFile(uploaded_file.read()))

    # TODO: Replace with real STT engine integration (e.g., Whisper)
    # For now, return a dummy transcription and the saved path
    return JsonResponse({
        'text': 'Transcription placeholder for ' + uploaded_file.name,
        'filename': uploaded_file.name,
        'media_path': save_path,
        'transcript': 'A new transcription for ' + uploaded_file.name + ' has generated.'
    })
