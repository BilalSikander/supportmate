import os
import uuid
from datetime import datetime, timedelta

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect,
                   render_template, request, url_for)
from flask_login import current_user, login_required
from sqlalchemy import func

from extensions import db
from models import (AppSetting, Conversation, Document, DocumentChunk, FAQ,
                    Lead, Message)
from services.docs import chunk_text, extract_text
from services.llm import generate_embedding
from services.rag import reindex_faq

admin_bp = Blueprint("admin", __name__)

ALLOWED_EXT = {"pdf", "txt", "md"}


def _admin_required():
    if not current_user.is_authenticated:
        abort(401)


# ---------------------------------------------------------------- dashboard
@admin_bp.route("/dashboard")
@login_required
def dashboard():
    total_conversations = Conversation.query.count()
    resolved = Conversation.query.filter_by(is_resolved=True).count()
    total_leads = Lead.query.count()
    total_docs = Document.query.filter_by(status="ready").count()

    today = datetime.utcnow().date()
    today_msgs = Message.query.filter(
        func.date(Message.created_at) == today).count()

    recent_convos = (Conversation.query
                     .order_by(Conversation.last_activity.desc()).limit(6).all())
    recent_leads = Lead.query.order_by(Lead.created_at.desc()).limit(5).all()

    # Last 7 days message volume
    labels, values = [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime("%b %d"))
        values.append(Message.query.filter(
            func.date(Message.created_at) == d).count())

    return render_template("dashboard.html",
                           total_conversations=total_conversations,
                           resolved=resolved,
                           total_leads=total_leads,
                           total_docs=total_docs,
                           today_msgs=today_msgs,
                           recent_convos=recent_convos,
                           recent_leads=recent_leads,
                           chart_labels=labels,
                           chart_values=values)


# ---------------------------------------------------------------- conversations
@admin_bp.route("/conversations")
@login_required
def conversations():
    convs = (Conversation.query
             .order_by(Conversation.last_activity.desc()).limit(100).all())
    return render_template("conversations.html", conversations=convs)


@admin_bp.route("/conversations/<int:cid>")
@login_required
def conversation_detail(cid):
    conv = Conversation.query.get_or_404(cid)
    return render_template("conversation_detail.html", conv=conv)


@admin_bp.route("/conversations/<int:cid>/resolve", methods=["POST"])
@login_required
def conversation_resolve(cid):
    conv = Conversation.query.get_or_404(cid)
    conv.is_resolved = True
    db.session.commit()
    flash("Marked as resolved.", "success")
    return redirect(url_for("admin.conversation_detail", cid=cid))


# ---------------------------------------------------------------- knowledge base
@admin_bp.route("/knowledge", methods=["GET", "POST"])
@login_required
def knowledge():
    if request.method == "POST":
        file = request.files.get("file")
        if not file or not file.filename:
            flash("No file selected.", "danger")
            return redirect(url_for("admin.knowledge"))
        ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        if ext not in ALLOWED_EXT:
            flash(f"Unsupported file type: .{ext}. Allowed: PDF, TXT, MD.", "danger")
            return redirect(url_for("admin.knowledge"))

        safe = f"{uuid.uuid4().hex}.{ext}"
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], safe)
        file.save(path)

        doc = Document(filename=file.filename, file_path=path, file_type=ext,
                       file_size=os.path.getsize(path), status="processing")
        db.session.add(doc)
        db.session.commit()

        try:
            text = extract_text(path, ext)
            if not text.strip():
                raise ValueError("No text could be extracted from the file.")
            chunks = chunk_text(text,
                                current_app.config["CHUNK_SIZE"],
                                current_app.config["CHUNK_OVERLAP"])
            for i, c in enumerate(chunks):
                db.session.add(DocumentChunk(
                    document_id=doc.id, chunk_index=i,
                    content=c, embedding=generate_embedding(c)))
            doc.chunk_count = len(chunks)
            doc.status = "ready"
            db.session.commit()
            flash(f"Uploaded and indexed '{file.filename}' ({len(chunks)} chunks).",
                  "success")
        except Exception as e:
            doc.status = "failed"
            doc.error_message = str(e)[:500]
            db.session.commit()
            flash(f"Processing failed: {e}", "danger")

        return redirect(url_for("admin.knowledge"))

    docs = Document.query.order_by(Document.uploaded_at.desc()).all()
    return render_template("knowledge.html", documents=docs)


@admin_bp.route("/knowledge/<int:did>/delete", methods=["POST"])
@login_required
def knowledge_delete(did):
    doc = Document.query.get_or_404(did)
    try:
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
    except OSError:
        pass
    db.session.delete(doc)
    db.session.commit()
    flash("Document deleted.", "success")
    return redirect(url_for("admin.knowledge"))


# ---------------------------------------------------------------- FAQs
@admin_bp.route("/faqs")
@login_required
def faqs():
    items = FAQ.query.order_by(FAQ.created_at.desc()).all()
    return render_template("faqs.html", faqs=items)


@admin_bp.route("/faqs/new", methods=["GET", "POST"])
@admin_bp.route("/faqs/<int:fid>/edit", methods=["GET", "POST"])
@login_required
def faq_edit(fid=None):
    faq = FAQ.query.get_or_404(fid) if fid else FAQ()
    if request.method == "POST":
        faq.question = (request.form.get("question") or "").strip()
        faq.answer = (request.form.get("answer") or "").strip()
        faq.category = (request.form.get("category") or "General").strip()
        faq.is_active = bool(request.form.get("is_active"))
        if not faq.question or not faq.answer:
            flash("Question and answer are required.", "danger")
            return render_template("faq_form.html", faq=faq, editing=bool(fid))
        if not fid:
            db.session.add(faq)
        reindex_faq(faq)
        db.session.commit()
        flash("FAQ saved.", "success")
        return redirect(url_for("admin.faqs"))
    return render_template("faq_form.html", faq=faq, editing=bool(fid))


@admin_bp.route("/faqs/<int:fid>/delete", methods=["POST"])
@login_required
def faq_delete(fid):
    faq = FAQ.query.get_or_404(fid)
    db.session.delete(faq)
    db.session.commit()
    flash("FAQ deleted.", "success")
    return redirect(url_for("admin.faqs"))


# ---------------------------------------------------------------- leads
@admin_bp.route("/leads")
@login_required
def leads():
    items = Lead.query.order_by(Lead.created_at.desc()).all()
    return render_template("leads.html", leads=items)


@admin_bp.route("/leads/<int:lid>/update", methods=["POST"])
@login_required
def lead_update(lid):
    lead = Lead.query.get_or_404(lid)
    lead.status = request.form.get("status") or lead.status
    if request.form.get("follow_up_at"):
        try:
            lead.follow_up_at = datetime.fromisoformat(request.form["follow_up_at"])
        except ValueError:
            pass
    db.session.commit()
    flash("Lead updated.", "success")
    return redirect(url_for("admin.leads"))


# ---------------------------------------------------------------- analytics
@admin_bp.route("/analytics")
@login_required
def analytics():
    total_convs = Conversation.query.count()
    total_msgs = Message.query.count()
    total_leads = Lead.query.count()
    conv_rate = round((total_leads / total_convs) * 100, 1) if total_convs else 0

    top_faqs = (FAQ.query.order_by(FAQ.hit_count.desc())
                .filter(FAQ.hit_count > 0).limit(10).all())

    lead_status = dict(db.session.query(Lead.status, func.count(Lead.id))
                       .group_by(Lead.status).all())
    lead_categories = dict(db.session.query(Lead.enquiry_category,
                                            func.count(Lead.id))
                           .group_by(Lead.enquiry_category).all())

    unresolved = Conversation.query.filter_by(is_resolved=False).count()

    return render_template("analytics.html",
                           total_convs=total_convs,
                           total_msgs=total_msgs,
                           total_leads=total_leads,
                           conv_rate=conv_rate,
                           top_faqs=top_faqs,
                           lead_status=lead_status,
                           lead_categories=lead_categories,
                           unresolved=unresolved)


# ---------------------------------------------------------------- settings
@admin_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        for key in ("company_name", "greeting_message",
                    "fallback_message", "support_email"):
            value = request.form.get(key, "").strip()
            setting = AppSetting.query.filter_by(key=key).first()
            if setting:
                setting.value = value
            else:
                db.session.add(AppSetting(key=key, value=value))
        db.session.commit()
        flash("Settings saved.", "success")
        return redirect(url_for("admin.settings"))

    settings_map = {s.key: s.value for s in AppSetting.query.all()}
    return render_template("settings.html", settings=settings_map)