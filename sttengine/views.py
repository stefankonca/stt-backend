from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

from sttengine.utils.summarization import summarize_transcript
from sttengine.utils.transcription import transcribe_audio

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

    transcript = transcribe_audio(
        audio_path=os.path.join('media', save_path),
        model_name="large-v3",
        device="auto",
        progress_bar=True
    )

    summary = summarize_transcript(
        transcript_text=transcript.get("text", ""),
        lm_model='Llama-3.1-8B-Instruct'
    )

    return JsonResponse({
        'transcript': transcript["text"],
        'summary': summary.get('markdown', '')
    })
