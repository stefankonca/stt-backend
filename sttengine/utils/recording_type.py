from typing import Literal

from sttengine.utils.summarization import _chat_text


RecordingType = Literal[
    "meeting",
    "interview",
    "lecture",
    "podcast",
    "personal_note",
    "sales_call",
    "support_call",
    "presentation",
    "brainstorming",
    "other",
]


def infer_recording_type(
    transcript_text: str,
    lm_model: str,
    temperature: float = 0.1,
) -> RecordingType:
    text = (transcript_text or "").strip()
    if not text:
        return "other"

    system = (
        "You classify the overall type of an audio recording based on its transcript."
    )
    user = (
        "Classify the transcript into ONE label from this set exactly: "
        "[meeting, interview, lecture, podcast, personal_note, sales_call, support_call, presentation, brainstorming, other].\n"
        "Respond with ONLY the label, no punctuation or extra words.\n\n"
        f"Transcript:\n" 
        f"""{text[:6000]}"""
    )

    label = (_chat_text(model=lm_model, system=system, user=user, temperature=temperature) or "").strip().lower()
    allowed = {
        "meeting",
        "interview",
        "lecture",
        "podcast",
        "personal_note",
        "sales_call",
        "support_call",
        "presentation",
        "brainstorming",
        "other",
    }
    if label not in allowed:
        for item in allowed:
            if item in label:
                return item
        return "other"
    return label