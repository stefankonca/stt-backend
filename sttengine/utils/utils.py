def chunk_text(text: str, max_chars: int):
    text = text or ""
    if max_chars <= 0 or len(text) <= max_chars:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        # try to break at whitespace for nicer chunks
        if end < len(text):
            ws = text.rfind(" ", start, end)
            if ws != -1 and ws > start + int(max_chars * 0.6):
                end = ws
        chunks.append(text[start:end].strip())
        start = end
    return [c for c in chunks if c]
