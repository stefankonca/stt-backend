import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

from sttengine.utils.summarization import summarize_transcript
from sttengine.utils.transcription import transcribe_audio
from sttengine.utils.recording_type import infer_recording_type
from sttengine.utils.qa import answer_question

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

    recording_type = infer_recording_type(
        transcript_text=transcript.get("text", ""),
        lm_model='Llama-3.1-8B-Instruct'
    )

    # Store latest results in session for subsequent QA requests
    print(f"transcript: {transcript.get('text', '')}")
    request.session['last_transcription'] = {
        'transcript': transcript.get('text', ''),
        'summary': summary.get('markdown', ''),
        'recordingType': recording_type,
    }
    request.session.modified = True
    request.session.save()
    print(f"request.session: {request.session.get('last_transcription')}")

    return JsonResponse({
        'transcript': transcript.get('text', ''),
        'summary': summary.get('markdown', ''),
        'recordingType': recording_type,
    })

@csrf_exempt
@require_http_methods(["POST"])
def generate_answer(request):
    raw = request.body or b""
    data = {}
    if raw:
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return JsonResponse({"error": "Invalid JSON body"}, status=400)

    question = (data.get('question') or '').strip()

    # Prefer provided values; otherwise fall back to last session values
    session_data = request.session.get('last_transcription') or {}
    transcript = (session_data.get('transcript') or '').strip()
    summary = (session_data.get('summary') or '').strip()
    recording_type = (session_data.get('recordingType') or '').strip()
    print(f"session_data: {session_data}")

    if not question:
        return JsonResponse({"error": "'question' is required"}, status=400)

    qa = answer_question(
        transcript_text=transcript,
        summary_markdown=summary,
        recording_type=recording_type,
        question=question,
        lm_model='Llama-3.1-8B-Instruct'
    )

    return JsonResponse({
        "question": question,
        "answer": qa.get("answer", ""),
        "recordingType": recording_type,
    })