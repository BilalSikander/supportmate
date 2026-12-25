import uuid
from datetime import datetime

from flask import Blueprint, jsonify, render_template, request
from extensions import db
from models import Conversation, FAQ, Lead, Message
from services.llm import chat_completion, is_available
from services.rag import search_chunks, search_faqs

chat_bp = Blueprint("chat", __name__)

SYSTEM_TEMPLATE = """You are SupportMate AI, a helpful customer support assistant.
Answer using ONLY the business knowledge provided below. If the answer is not
present, say you don't have that information and offer to have someone contact them.

When the user expresses interest in a product/service, asks for pricing, a demo,
or to be contacted, be extra helpful and end your reply with the exact token:
[LEAD_INTEREST]

--- BUSINESS FAQs ---
{faqs}

--- DOCUMENT EXCERPTS ---
{docs}
"""


def _build_context(faq_matches, chunk_matches):
    faq_text = "\n".join(f"Q: {f.question}\nA: {f.answer}" for _, f in faq_matches) \
        or "(no matching FAQs)"
    doc_text = "\n---\n".join(c.content for _, c in chunk_matches) \
        or "(no relevant documents)"
    return SYSTEM_TEMPLATE.format(faqs=faq_text, docs=doc_text)


@chat_bp.route("/")
@chat_bp.route("/chat")
def chat_page():
    return render_template("chat.html")


@chat_bp.route("/api/suggestions")
def api_suggestions():
    faqs = FAQ.query.filter_by(is_active=True).order_by(FAQ.hit_count.desc()).limit(4).all()
    suggestions = [f.question for f in faqs] or [
        "What are your opening hours?",
        "How do I get in touch with support?",
        "What services do you offer?",
        "Where are you located?",
    ]
    return jsonify(suggestions=suggestions)


@chat_bp.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id") or str(uuid.uuid4())
    text = (data.get("message") or "").strip()

    if not text:
        return jsonify(error="Empty message"), 400
    if len(text) > 2000:
        return jsonify(error="Message too long (2000 char max)"), 400

    conv = Conversation.query.filter_by(session_id=session_id).first()
    if not conv:
        conv = Conversation(session_id=session_id)
        db.session.add(conv)
        db.session.commit()

    user_msg = Message(conversation_id=conv.id, role="user", content=text)
    db.session.add(user_msg)
    conv.last_activity = datetime.utcnow()
    db.session.commit()

    faq_matches = search_faqs(text)
    chunk_matches = search_chunks(text)

    # Direct FAQ short-circuit — highest-confidence answer wins without LLM
    if faq_matches and faq_matches[0][0] >= 0.72:
        reply = faq_matches[0][1].answer
        needs_lead = False
        sources = [{"type": "faq", "id": faq_matches[0][1].id,
                    "question": faq_matches[0][1].question,
                    "score": round(faq_matches[0][0], 2)}]
    else:
        history = (Message.query.filter_by(conversation_id=conv.id)
                   .order_by(Message.created_at).limit(20).all())
        messages = [{"role": "system", "content": _build_context(faq_matches, chunk_matches)}]
        for h in history:
            messages.append({"role": h.role, "content": h.content})

        reply = chat_completion(messages) if is_available() else None
        if not reply:
            # Graceful fallback chain
            if chunk_matches:
                reply = chunk_matches[0][1].content[:600]
            elif faq_matches:
                reply = faq_matches[0][1].answer
            else:
                reply = ("I'm sorry, I don't have information about that yet. "
                         "Would you like us to have someone contact you?")
        needs_lead = "[LEAD_INTEREST]" in reply
        reply = reply.replace("[LEAD_INTEREST]", "").strip()
        sources = []
        for score, faq in faq_matches:
            sources.append({"type": "faq", "id": faq.id,
                            "question": faq.question, "score": round(score, 2)})
        for score, ch in chunk_matches:
            sources.append({"type": "document", "id": ch.document_id,
                            "document": ch.document.filename,
                            "score": round(score, 2)})

    assistant_msg = Message(conversation_id=conv.id, role="assistant",
                            content=reply, sources=sources or None)
    db.session.add(assistant_msg)

    if faq_matches:
        faq_matches[0][1].hit_count = (faq_matches[0][1].hit_count or 0) + 1
    for _, ch in chunk_matches[:1]:
        ch.hit_count = (ch.hit_count or 0) + 1

    db.session.commit()

    return jsonify(message=reply, sources=sources, needs_lead=needs_lead,
                   conversation_id=conv.id, session_id=session_id)


@chat_bp.route("/api/leads", methods=["POST"])
def api_create_lead():
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()

    if not name or (not email and not phone):
        return jsonify(error="Name and at least one contact method required"), 400

    conv = Conversation.query.filter_by(session_id=session_id).first()
    lead = Lead(
        conversation_id=conv.id if conv else None,
        name=name, email=email or None, phone=phone or None,
        enquiry_category=(data.get("category") or "General").strip(),
        message=data.get("message"),
    )
    db.session.add(lead)
    if conv:
        conv.lead_captured = True
        conv.last_activity = datetime.utcnow()
    db.session.commit()
    return jsonify(id=lead.id, status="ok")