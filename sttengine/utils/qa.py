from typing import Dict

from sttengine.utils.summarization import _chat_text


def answer_question(
    transcript_text: str,
    summary_markdown: str,
    recording_type: str,
    question: str,
    lm_model: str,
    temperature: float = 0.2,
) -> Dict[str, str]:
    system = (
        "You are a helpful assistant. Answer the user's question using ONLY the provided transcript and notes."
        " If the answer is not explicitly supported by the context, say 'I am not sure from the recording.'"
    )
    user = (
        f"Recording type: {recording_type}\n\n"
        f"Summary notes (Markdown):\n{summary_markdown}\n\n"
        f"Transcript:\n{transcript_text[:12000]}\n\n"
        f"Question: {question}\n"
        f"Provide a concise, direct answer in 1-3 sentences."
    )
    answer = _chat_text(model=lm_model, system=system, user=user, temperature=temperature)
    return {"answer": answer, "notes": ""}
