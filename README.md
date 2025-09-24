## STT Backend (Django) – with React frontend

This backend provides a simple speech-to-text pipeline for a React app (Vite at http://localhost:5173):
- Upload audio → transcribe (Faster-Whisper)
- Summarize and classify recording type (via LM Studio-compatible OpenAI API)
- Ask follow-up questions grounded in transcript/summary/type

### Requirements
- Python 3.11+
- pip / venv
- Optional GPU for Faster-Whisper

### Install
```bash
pip install -r requirements.txt
```

### Environment
Set LM Studio endpoint and key if using LM Studio locally (defaults shown):
```bash
set LMSTUDIO_BASE_URL=http://localhost:1234/v1
set LMSTUDIO_API_KEY=lm-studio
```

Model names used in code (adjust as needed):
- Transcription: `large-v3` (Faster-Whisper)
- LLM: `Llama-3.1-8B-Instruct`

### Run
```bash
python manage.py runserver 0.0.0.0:8000
```

### CORS and Cookies
The backend allows `http://localhost:5173` and `http://127.0.0.1:5173`. For session-based QA, the frontend must send cookies:
```js
fetch('http://localhost:8000/stt/transcription', { method: 'POST', body: formData, credentials: 'include' })
fetch('http://localhost:8000/stt/transcription/answer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question }), credentials: 'include' })
```

### API
- POST `/stt/transcription`
  - Form-Data: `file` (or `audio`)
  - Response: `{ transcript, summary, recordingType }`
- POST `/stt/transcription/answer`
  - JSON Body: `{ question }` (optional: `transcript`, `summary`, `recordingType`)
  - Uses last session values if not provided
  - Response: `{ question, answer, recordingType }`

### Example (curl)
```bash
# Transcribe
curl -X POST http://localhost:8000/stt/transcription \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.wav"

# Ask a question (cookies needed for session; use your client/browser)
curl -X POST http://localhost:8000/stt/transcription/answer \
  -H "Content-Type: application/json" \
  -d '{"question":"What were the next steps?"}'
```

### Files of interest
- `mysite/settings.py`: CORS and MEDIA setup
- `mysite/urls.py`: routes and media serving in DEBUG
- `sttengine/views.py`: upload, summarize, classify, and QA endpoints
- `sttengine/utils/transcription.py`: Faster-Whisper wrapper
- `sttengine/utils/summarization.py`: LM Studio summarization helpers
- `sttengine/utils/recording_type.py`: transcript → recordingType classifier
- `sttengine/utils/qa.py`: transcript/summary/type → answer

### Troubleshooting
- If session data is missing in QA: ensure `credentials: 'include'` on frontend requests.
- Faster-Whisper on Windows: ensure compatible `numpy`/`torch`; consider installing torch from the official wheel index for your CUDA/CPU.


