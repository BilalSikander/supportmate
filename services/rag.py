"""Retrieval-augmented generation helpers."""
from flask import current_app
from extensions import db
from models import DocumentChunk, FAQ
from services.llm import cosine_similarity, generate_embedding


def embed(text):
    return generate_embedding(text)


def search_chunks(query, top_k=None, threshold=None):
    top_k = top_k or current_app.config.get("TOP_K", 4)
    threshold = threshold if threshold is not None else current_app.config.get(
        "SIMILARITY_THRESHOLD", 0.30)
    q_emb = embed(query)

    scored = []
    for c in DocumentChunk.query.filter(DocumentChunk.embedding.isnot(None)):
        if not c.embedding or len(c.embedding) != len(q_emb):
            continue
        s = cosine_similarity(q_emb, c.embedding)
        if s >= threshold:
            scored.append((s, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]


def search_faqs(query, threshold=None, top_k=2):
    threshold = threshold or current_app.config.get("FAQ_THRESHOLD", 0.55)
    q_emb = embed(query)

    scored = []
    for f in FAQ.query.filter_by(is_active=True).filter(FAQ.embedding.isnot(None)):
        if not f.embedding or len(f.embedding) != len(q_emb):
            continue
        s = cosine_similarity(q_emb, f.embedding)
        if s >= threshold:
            scored.append((s, f))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]


def reindex_faq(faq):
    """Recompute an FAQ's embedding."""
    faq.embedding = embed(f"{faq.question} {faq.answer}")
    db.session.add(faq)