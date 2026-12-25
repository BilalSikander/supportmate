"""Text extraction and chunking for uploaded documents."""
from pypdf import PdfReader


def extract_text(file_path, file_type):
    if (file_type or "").lower() == "pdf" or file_path.lower().endswith(".pdf"):
        reader = PdfReader(file_path)
        parts = []
        for page in reader.pages:
            parts.append((page.extract_text() or "") + "\n")
        return "".join(parts)
    if file_path.lower().endswith((".txt", ".md", ".csv")):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    return ""


def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    if not words:
        return []
    step = max(1, chunk_size - overlap)
    chunks, i = [], 0
    while i < len(words):
        piece = " ".join(words[i:i + chunk_size]).strip()
        if piece:
            chunks.append(piece)
        if i + chunk_size >= len(words):
            break
        i += step
    return chunks