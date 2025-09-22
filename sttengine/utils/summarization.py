import os
from typing import Dict, Any, List
from openai import OpenAI

from sttengine.utils.utils import chunk_text


def _client() -> OpenAI:
    base_url = os.getenv("LMSTUDIO_BASE_URL", "http://localhost:1234/v1")
    api_key = os.getenv("LMSTUDIO_API_KEY", "lm-studio")
    return OpenAI(base_url=base_url, api_key=api_key)


def _chat_json(model: str, system: str, user: str, temperature: float = 0.2) -> Dict[str, Any]:
    client = _client()
    resp = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    content = resp.choices[0].message.content or "{}"
    try:
        import orjson
        return orjson.loads(content)
    except Exception:
        return {"raw": content}


def _chat_text(model: str, system: str, user: str, temperature: float = 0.2) -> str:
    client = _client()
    resp = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return (resp.choices[0].message.content or "").strip()


def summarize_transcript(
    transcript_text: str,
    lm_model: str,
    temperature: float = 0.2,
    max_chars: int = 4000,
) -> Dict[str, Any]:
    if not lm_model:
        raise ValueError("LM Studio model name is required. Pass --model or set LMSTUDIO_MODEL")

    chunks = chunk_text(transcript_text, max_chars=max_chars)

    # Step 1: map summaries per chunk
    per_chunk: List[Dict[str, Any]] = []
    for idx, chunk in enumerate(chunks, start=1):
        system = (
            "You are a precise note-taker. Create a compact JSON summary of the given transcript chunk."
        )
        user = (
            f"Return a JSON object with keys: bullets, key_terms, action_items.\n"
            f"- bullets: 5-10 concise bullet points\n"
            f"- key_terms: important names, products, orgs, numbers\n"
            f"- action_items: list of tasks with owner if present\n"
            f"Transcript chunk {idx}/{len(chunks)}:\n"
            f"\"\"\"\n{chunk}\n\"\"\"\n"
        )
        per_chunk.append(
            _chat_json(
                model=lm_model,
                system=system,
                user=user,
                temperature=temperature,
            )
        )

    # Step 2: reduce to final structured JSON
    system_reduce = "You are an expert executive assistant. Merge notes into a single structured JSON."
    user_reduce = f"""
        Given JSON notes from multiple chunks, merge and normalize.
        Return a single JSON object with keys:
        - title: short, specific
        - tl;dr: 3-5 sentence executive summary
        - agenda: ordered list of topics
        - sections: array of objects {{heading, bullets}}
        - action_items: array of objects {{description, owner, due}}
        - decisions: array of concise decisions
        - risks: array of concise risks
        - entities: array of key names/terms mentioned

        Notes:
        {per_chunk}
    """

    structured = _chat_json(
        model=lm_model,
        system=system_reduce,
        user=user_reduce,
        temperature=temperature,
    )

    # Step 3: produce clean Markdown
    system_md = "You format structured meeting notes into clean, readable Markdown."
    user_md = f"""
Create a readable Markdown from this JSON. Use clear headings and lists.
JSON:
{structured}
"""
    markdown = _chat_text(
        model=lm_model,
        system=system_md,
        user=user_md,
        temperature=temperature,
    )

    return {
        **structured,
        "markdown": markdown,
    }
