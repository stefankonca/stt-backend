from typing import Dict, Any
from faster_whisper import WhisperModel
from tqdm import tqdm

def transcribe_audio(
    audio_path: str,
    model_name: str = "large-v3",
    language: str = "auto",
    device: str = "auto",
    compute_type: str = "int8",
    progress_bar: bool = True,
) -> Dict[str, Any]:
    if device == "auto":
        device_to_use = "cuda"
        try:
            import torch  # type: ignore
            if not torch.cuda.is_available():
                device_to_use = "cpu"
        except Exception:
            device_to_use = "cpu"
    else:
        device_to_use = device

    model = WhisperModel(model_name, device=device_to_use, compute_type=compute_type)

    segments, info = model.transcribe(
        audio_path,
        language=None if language == "auto" else language,
        beam_size=5,
        vad_filter=True,
        word_timestamps=False,
    )

    collected = []
    total = info.duration if hasattr(info, "duration") else None

    if progress_bar:
        seg_iter = list(segments)
        for seg in tqdm(seg_iter, desc="Transcribing", unit="seg"):
            collected.append(
                {
                    "id": seg.id,
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text.strip(),
                }
            )
    else:
        for seg in segments:
            collected.append(
                {
                    "id": seg.id,
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text.strip(),
                }
            )

    full_text = " ".join(s["text"] for s in collected).strip()

    return {
        "language": info.language if hasattr(info, "language") else None,
        "duration": info.duration if hasattr(info, "duration") else None,
        "segments": collected,
        "text": full_text,
    }