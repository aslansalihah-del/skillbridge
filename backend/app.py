"""
app.py
-------
SkillBridge backend: a Flask REST API.
Every route returns JSON (except the generated resume, which is a PDF).

Run locally:   python app.py        -> http://127.0.0.1:5000
Run online:    gunicorn app:app     (Render does this)
"""
import hashlib
import io
import json
import os
import platform
import re
import secrets
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

load_dotenv()  # read the .env file (local testing) BEFORE importing our modules

from flask import Flask, g, jsonify, request, send_file, send_from_directory  # noqa: E402
from flask_cors import CORS  # noqa: E402

import chatbot  # noqa: E402
from auth import (ADMIN_EMAIL, JWT_SECRET, check_password, get_setting, hash_password,  # noqa: E402
                  login_required, make_token)
from db import IS_POSTGRES, close_db, init_db, now, query  # noqa: E402
from file_reader import SUPPORTED as SUPPORTED_FILES  # noqa: E402
from mailer import mail_mode, reset_email, send_email  # noqa: E402
from matcher import analyze_target, lower_set, match_job, split_skills, suggestions  # noqa: E402
from resume_builder import build_resume_pdf  # noqa: E402
from resume_parser import parse_resume  # noqa: E402
from skills_data import ROLES, SKILLS, canonical_skill, learning_links  # noqa: E402

if IS_POSTGRES and JWT_SECRET == "dev-secret-change-me":
    raise RuntimeError("Set the JWT_SECRET environment variable before running online.")

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://127.0.0.1:5000").strip().rstrip("/")
if not FRONTEND_URL.startswith("http"):
    FRONTEND_URL = "https://" + FRONTEND_URL  # "site.netlify.app" -> "https://site.netlify.app"
STARTED_AT = time.time()
VERSION = "1.0.0"

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # hard limit: 10 MB uploads
CORS(app)  # allow the Netlify frontend to call this API
app.teardown_appcontext(close_db)

with app.app_context():
    init_db()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def body():
    return request.get_json(silent=True) or {}


def log(action, details="", user_id=None):
    """Save an entry in the activity log (visible in the admin panel)."""
    if user_id is None and "user" in g:
        user_id = g.user["id"]
    query("INSERT INTO activity (user_id, action, details, created_at) VALUES (?, ?, ?, ?)",
          (user_id, action, details[:300], now()), commit=True)


def user_skills(user=None):
    return split_skills((user or g.user)["skills"])


def save_skills(user_id, skills):
    seen, result = set(), []
    for s in skills:
        c = canonical_skill(s)
        if c and c.lower() not in seen:
            seen.add(c.lower())
            result.append(c)
    query("UPDATE users SET skills = ? WHERE id = ?", (", ".join(result), user_id), commit=True)
    return result


def public_user(u):
    return {"id": u["id"], "name": u["name"], "email": u["email"], "role": u["role"],
            "phone": u["phone"], "skills": split_skills(u["skills"]),
            "created_at": u["created_at"], "is_blocked": bool(u["is_blocked"])}


def all_jobs():
    return query("SELECT * FROM jobs ORDER BY id")


def liked_ids(user_id):
    return {r["job_id"] for r in query("SELECT job_id FROM liked_jobs WHERE user_id = ?", (user_id,))}


def valid_email(email):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email or "") is not None


def qualification(user):
    """A user is qualified when they have every skill of every dream job they saved."""
    mine = lower_set(user_skills(user))
    targets = query("SELECT * FROM target_jobs WHERE user_id = ? ORDER BY id", (user["id"],))
    status = []
    for t in targets:
        req = split_skills(t["required_skills"])
        missing = [s for s in req if s.lower() not in mine]
        status.append({"id": t["id"], "title": t["title"], "required": req, "missing": missing,
                       "qualified": not missing})
    qualified = bool(targets) and all(t["qualified"] for t in status)
    return qualified, status


# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return jsonify(status="ok", version=VERSION, time=now())


_SELFTEST = {}


@app.get("/api/selftest")
def selftest():
    """Reads the bundled sample photo + Word resume to prove file reading / OCR works on this server.
    The result is remembered, so it only does the heavy work once per server start."""
    if not _SELFTEST:
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "selftest")
        for name in ("resume.docx", "photo.jpg"):
            started = time.time()
            try:
                with open(os.path.join(folder, name), "rb") as fh:
                    parsed = parse_resume(fh.read(), name)
                _SELFTEST[name] = {"ok": len(parsed["skills"]) >= 5, "name": parsed["name"],
                                   "skills": parsed["skills"], "seconds": round(time.time() - started, 1)}
            except Exception as e:
                _SELFTEST[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"[:300]}
    return jsonify(_SELFTEST)


@app.get("/api/public/settings")
def public_settings():
    return jsonify(announcement=get_setting("announcement"),
                   maintenance=get_setting("maintenance_mode") == "1",
                   allow_signups=get_setting("allow_signups", "1") == "1",
                   bot_name=get_setting("bot_name", "SkillBot"))


@app.get("/api/roles")
def roles():
    return jsonify(roles=sorted(ROLES), skills=sorted(SKILLS))


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
@app.post("/api/auth/signup")
def signup():
    d = body()
    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    if get_setting("allow_signups", "1") != "1" and email != ADMIN_EMAIL:
        return jsonify(error="New sign-ups are currently disabled."), 403
    if not name or not valid_email(email):
        return jsonify(error="Please enter your name and a valid email."), 400
    if len(password) < 6:
        return jsonify(error="Password must be at least 6 characters."), 400
    if query("SELECT id FROM users WHERE email = ?", (email,), one=True):
        return jsonify(error="An account with this email already exists."), 409

    role = "admin" if email == ADMIN_EMAIL else "user"
    user = query("INSERT INTO users (name, email, password_hash, role, created_at) "
                 "VALUES (?, ?, ?, ?, ?) RETURNING *",
                 (name, email, hash_password(password), role, now()), one=True, commit=True)
    log("signup", email, user["id"])
    return jsonify(token=make_token(user), user=public_user(user)), 201


@app.post("/api/auth/login")
def login():
    d = body()
    email = (d.get("email") or "").strip().lower()
    user = query("SELECT * FROM users WHERE email = ?", (email,), one=True)
    if not user or not check_password(d.get("password") or "", user["password_hash"]):
        return jsonify(error="Wrong email or password."), 401
    if user["is_blocked"]:
        return jsonify(error="Your account has been blocked. Contact support."), 403
    if email == ADMIN_EMAIL and user["role"] != "admin":  # the main admin is always admin
        query("UPDATE users SET role = 'admin' WHERE id = ?", (user["id"],), commit=True)
        user["role"] = "admin"
    if user["role"] != "admin" and get_setting("maintenance_mode") == "1":
        return jsonify(error="SkillBridge is under maintenance. Please try again later."), 503
    log("login", email, user["id"])
    return jsonify(token=make_token(user), user=public_user(user))


@app.post("/api/auth/forgot")
def forgot_password():
    email = (body().get("email") or "").strip().lower()
    user = query("SELECT * FROM users WHERE email = ?", (email,), one=True)
    if not user:  # same answer either way, so nobody can test which emails exist
        return jsonify(message="If an account exists for that email, a reset link has been sent to it.")
    return jsonify(send_reset_link(user))


def send_reset_link(user):
    """Create a one-time token (valid 30 min), store its hash and email the link via Gmail."""
    email = user["email"]
    reply = {"message": "If an account exists for that email, a reset link has been sent to it."}
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M:%S")
    query("INSERT INTO password_resets (user_id, token_hash, expires_at) VALUES (?, ?, ?)",
          (user["id"], hashlib.sha256(token.encode()).hexdigest(), expires), commit=True)
    link = f"{FRONTEND_URL}/reset.html?token={token}"
    html, text = reset_email(user["name"], link)
    sent = send_email(email, "Reset your SkillBridge password", html, text)
    log("password_reset_requested", f"email sent: {sent}", user["id"])
    reply["sent"] = sent
    if not sent and not IS_POSTGRES:
        reply["dev_link"] = link  # local testing only: show the link when no email is set up
    return reply


@app.post("/api/auth/reset")
def reset_password():
    d = body()
    token, password = d.get("token") or "", d.get("password") or ""
    if len(password) < 6:
        return jsonify(error="Password must be at least 6 characters."), 400
    row = query("SELECT * FROM password_resets WHERE token_hash = ? AND used = 0",
                (hashlib.sha256(token.encode()).hexdigest(),), one=True)
    if not row or row["expires_at"] < now():
        return jsonify(error="This reset link is invalid or has expired."), 400
    query("UPDATE users SET password_hash = ? WHERE id = ?",
          (hash_password(password), row["user_id"]), commit=True)
    query("UPDATE password_resets SET used = 1 WHERE user_id = ?", (row["user_id"],), commit=True)
    log("password_reset_done", "", row["user_id"])
    return jsonify(message="Password changed. You can now log in.")


# ---------------------------------------------------------------------------
# Profile + resume upload
# ---------------------------------------------------------------------------
@app.get("/api/me")
@login_required()
def me():
    resume = query("SELECT id, file_name, uploaded_at FROM resumes WHERE user_id = ? "
                   "ORDER BY id DESC LIMIT 1", (g.user["id"],), one=True)
    qualified, _ = qualification(g.user)
    counts = {
        "liked": query("SELECT COUNT(*) AS n FROM liked_jobs WHERE user_id = ?", (g.user["id"],), one=True)["n"],
        "targets": query("SELECT COUNT(*) AS n FROM target_jobs WHERE user_id = ?", (g.user["id"],), one=True)["n"],
        "to_learn": query("SELECT COUNT(*) AS n FROM skill_tracker WHERE user_id = ? AND status != 'learned'",
                          (g.user["id"],), one=True)["n"],
    }
    return jsonify(user=public_user(g.user), resume=resume, qualified=qualified, counts=counts)


@app.put("/api/me")
@login_required()
def update_me():
    d = body()
    name = (d.get("name") or g.user["name"]).strip()
    phone = (d.get("phone") if d.get("phone") is not None else g.user["phone"]).strip()
    query("UPDATE users SET name = ?, phone = ? WHERE id = ?", (name, phone, g.user["id"]), commit=True)
    if isinstance(d.get("skills"), list):
        save_skills(g.user["id"], d["skills"])
    user = query("SELECT * FROM users WHERE id = ?", (g.user["id"],), one=True)
    return jsonify(user=public_user(user))


@app.post("/api/resume")
@login_required()
def upload_resume():
    f = request.files.get("resume")
    if not f or not f.filename:
        return jsonify(error="Please choose your resume file."), 400
    if not f.filename.lower().endswith(SUPPORTED_FILES):
        return jsonify(error="This file type isn't supported. Use PDF, Word (.docx/.doc), "
                             ".odt, .rtf, .txt or an image (PNG, JPG, WEBP, HEIC...)."), 400
    data = f.read()
    max_mb = float(get_setting("max_resume_mb", "5") or 5)
    if len(data) > max_mb * 1024 * 1024:
        return jsonify(error=f"File is too big. Maximum size is {max_mb:g} MB."), 400
    try:
        parsed = parse_resume(data, f.filename)
    except Exception as e:
        print(f"[resume] could not read {f.filename}: {e!r}")
        return jsonify(error="Could not read this file. It may be damaged or password-protected — "
                             "try saving it again as PDF or Word."), 400
    if len(parsed["text"].strip()) < 20:
        return jsonify(error="We couldn't find any text in this file. If it's a photo, make sure it's "
                             "clear, well lit and not blurry."), 400

    text = parsed.pop("text")
    query("INSERT INTO resumes (user_id, file_name, raw_text, parsed_json, skills, uploaded_at) "
          "VALUES (?, ?, ?, ?, ?, ?)",
          (g.user["id"], f.filename, text[:20000], json.dumps(parsed), ", ".join(parsed["skills"]), now()),
          commit=True)
    skills = save_skills(g.user["id"], user_skills() + parsed["skills"])
    if parsed["phone"] and not g.user["phone"]:
        query("UPDATE users SET phone = ? WHERE id = ?", (parsed["phone"], g.user["id"]), commit=True)
    log("resume_uploaded", f"{f.filename} ({len(parsed['skills'])} skills)")
    return jsonify(detected=parsed["skills"], skills=skills, parsed=parsed)


@app.get("/api/resumes")
@login_required()
def my_resumes():
    rows = query("SELECT id, file_name, skills, uploaded_at FROM resumes WHERE user_id = ? ORDER BY id DESC",
                 (g.user["id"],))
    for r in rows:
        r["skills"] = split_skills(r["skills"])
    return jsonify(resumes=rows)


@app.delete("/api/resumes/<int:resume_id>")
@login_required()
def delete_resume(resume_id):
    """Delete an uploaded resume (e.g. uploaded by mistake) and the skills it added.
    Skills are KEPT if another remaining resume also has them or the user marked them learned."""
    r = query("SELECT * FROM resumes WHERE id = ? AND user_id = ?", (resume_id, g.user["id"]), one=True)
    if not r:
        return jsonify(error="Resume not found."), 404
    query("DELETE FROM resumes WHERE id = ?", (resume_id,), commit=True)

    keep = set()
    for other in query("SELECT skills FROM resumes WHERE user_id = ?", (g.user["id"],)):
        keep |= lower_set(split_skills(other["skills"]))
    keep |= {row["skill"].lower() for row in query(
        "SELECT skill FROM skill_tracker WHERE user_id = ? AND status = 'learned'", (g.user["id"],))}
    from_this = lower_set(split_skills(r["skills"])) - keep
    remaining = [s for s in user_skills() if s.lower() not in from_this]
    skills = save_skills(g.user["id"], remaining)
    log("resume_deleted", f"{r['file_name']} ({len(from_this)} skills removed)")
    return jsonify(ok=True, removed=sorted(from_this), skills=skills)


# ---------------------------------------------------------------------------
# Jobs, likes, suggestions
# ---------------------------------------------------------------------------
@app.get("/api/jobs")
@login_required()
def jobs():
    q = (request.args.get("q") or "").lower().strip()
    location = (request.args.get("location") or "").lower().strip()
    job_type = (request.args.get("type") or "").lower().strip()
    min_match = int(request.args.get("min_match") or 0)
    mine, liked = user_skills(), liked_ids(g.user["id"])

    result = []
    for j in all_jobs():
        text = f"{j['title']} {j['company']} {j['skills']}".lower()
        if q and q not in text:
            continue
        if location and location not in (j["location"] or "").lower():
            continue
        if job_type and job_type != (j["job_type"] or "").lower():
            continue
        m = match_job(mine, split_skills(j["skills"]))
        if m["match"] < min_match:
            continue
        result.append({**j, **m, "liked": j["id"] in liked})
    result.sort(key=lambda r: r["match"], reverse=True)
    locations = sorted({j["location"] for j in all_jobs() if j["location"]})
    return jsonify(jobs=result, locations=locations)


@app.post("/api/jobs/<int:job_id>/like")
@login_required()
def like(job_id):
    job = query("SELECT id, title FROM jobs WHERE id = ?", (job_id,), one=True)
    if not job:
        return jsonify(error="Job not found."), 404
    if not query("SELECT id FROM liked_jobs WHERE user_id = ? AND job_id = ?", (g.user["id"], job_id), one=True):
        query("INSERT INTO liked_jobs (user_id, job_id, liked_at) VALUES (?, ?, ?)",
              (g.user["id"], job_id, now()), commit=True)
        log("job_liked", job["title"])
    return jsonify(liked=True)


@app.delete("/api/jobs/<int:job_id>/like")
@login_required()
def unlike(job_id):
    query("DELETE FROM liked_jobs WHERE user_id = ? AND job_id = ?", (g.user["id"], job_id), commit=True)
    return jsonify(liked=False)


@app.get("/api/liked")
@login_required()
def liked_jobs():
    rows = query("SELECT j.*, l.liked_at FROM liked_jobs l JOIN jobs j ON j.id = l.job_id "
                 "WHERE l.user_id = ? ORDER BY l.id DESC", (g.user["id"],))
    mine = user_skills()
    return jsonify(jobs=[{**r, **match_job(mine, split_skills(r["skills"])), "liked": True} for r in rows])


@app.get("/api/suggestions")
@login_required()
def get_suggestions():
    return jsonify(suggestions(user_skills(), all_jobs(), liked_ids(g.user["id"])))


# ---------------------------------------------------------------------------
# Dream job (manually entered wanted job) + skill tracker
# ---------------------------------------------------------------------------
@app.post("/api/target/analyze")
@login_required()
def target_analyze():
    title = (body().get("title") or "").strip()
    if not title:
        return jsonify(error="Type a job title first."), 400
    return jsonify(analyze_target(title, user_skills(), all_jobs()))


@app.post("/api/target")
@login_required()
def target_save():
    title = (body().get("title") or "").strip()
    result = analyze_target(title, user_skills(), all_jobs())
    if not result["found"]:
        return jsonify(error=result["message"]), 400
    role = result["role"]
    if not query("SELECT id FROM target_jobs WHERE user_id = ? AND title = ?", (g.user["id"], role), one=True):
        query("INSERT INTO target_jobs (user_id, title, required_skills, created_at) VALUES (?, ?, ?, ?)",
              (g.user["id"], role, ", ".join(result["required"]), now()), commit=True)
    added = 0
    for skill in result["missing"]:
        if not query("SELECT id FROM skill_tracker WHERE user_id = ? AND skill = ?", (g.user["id"], skill), one=True):
            query("INSERT INTO skill_tracker (user_id, skill, source, status, added_at, updated_at) "
                  "VALUES (?, ?, ?, 'to_learn', ?, ?)", (g.user["id"], skill, role, now(), now()), commit=True)
            added += 1
    query("UPDATE users SET resume_decision = NULL WHERE id = ?", (g.user["id"],), commit=True)
    log("dream_job_added", role)
    return jsonify(message=f"{role} saved. {added} skill(s) added to your tracker.", added=added)


@app.delete("/api/target/<int:target_id>")
@login_required()
def target_delete(target_id):
    t = query("SELECT * FROM target_jobs WHERE id = ? AND user_id = ?", (target_id, g.user["id"]), one=True)
    if not t:
        return jsonify(error="Not found."), 404
    query("DELETE FROM target_jobs WHERE id = ?", (target_id,), commit=True)
    query("DELETE FROM skill_tracker WHERE user_id = ? AND source = ? AND status != 'learned'",
          (g.user["id"], t["title"]), commit=True)
    return jsonify(ok=True)


@app.get("/api/tracker")
@login_required()
def tracker():
    items = query("SELECT * FROM skill_tracker WHERE user_id = ? ORDER BY id", (g.user["id"],))
    for it in items:
        it["links"] = learning_links(it["skill"])
    qualified, targets = qualification(g.user)
    learned = sum(1 for i in items if i["status"] == "learned")
    return jsonify(items=items, targets=targets, qualified=qualified,
                   progress=round(100 * learned / len(items)) if items else (100 if qualified else 0),
                   resume_decision=g.user["resume_decision"])


@app.post("/api/tracker")
@login_required()
def tracker_add():
    skill = canonical_skill(body().get("skill"))
    if not skill:
        return jsonify(error="Type a skill."), 400
    if query("SELECT id FROM skill_tracker WHERE user_id = ? AND skill = ?", (g.user["id"], skill), one=True):
        return jsonify(error="That skill is already in your tracker."), 409
    query("INSERT INTO skill_tracker (user_id, skill, source, status, added_at, updated_at) "
          "VALUES (?, ?, 'Added by you', 'to_learn', ?, ?)", (g.user["id"], skill, now(), now()), commit=True)
    return jsonify(ok=True), 201


@app.put("/api/tracker/<int:item_id>")
@login_required()
def tracker_update(item_id):
    status = body().get("status")
    if status not in ("to_learn", "learning", "learned"):
        return jsonify(error="Invalid status."), 400
    item = query("SELECT * FROM skill_tracker WHERE id = ? AND user_id = ?", (item_id, g.user["id"]), one=True)
    if not item:
        return jsonify(error="Not found."), 404
    query("UPDATE skill_tracker SET status = ?, updated_at = ? WHERE id = ?", (status, now(), item_id), commit=True)

    # Learned skills become part of the user's profile skills
    skills = user_skills()
    if status == "learned":
        save_skills(g.user["id"], skills + [item["skill"]])
        log("skill_learned", item["skill"])
    elif item["status"] == "learned":
        save_skills(g.user["id"], [s for s in skills if s.lower() != item["skill"].lower()])

    user = query("SELECT * FROM users WHERE id = ?", (g.user["id"],), one=True)
    qualified, _ = qualification(user)
    return jsonify(ok=True, qualified=qualified)


@app.delete("/api/tracker/<int:item_id>")
@login_required()
def tracker_delete(item_id):
    query("DELETE FROM skill_tracker WHERE id = ? AND user_id = ?", (item_id, g.user["id"]), commit=True)
    return jsonify(ok=True)


# ---------------------------------------------------------------------------
# ATS-friendly resume builder (only after the user says YES)
# ---------------------------------------------------------------------------
@app.post("/api/resume-builder/decision")
@login_required()
def resume_decision():
    decision = body().get("decision")
    if decision not in ("yes", "skip"):
        return jsonify(error="Decision must be 'yes' or 'skip'."), 400
    query("UPDATE users SET resume_decision = ? WHERE id = ?", (decision, g.user["id"]), commit=True)
    log("resume_decision", decision)
    return jsonify(ok=True, decision=decision)


@app.get("/api/resume-builder/prefill")
@login_required()
def resume_prefill():
    if g.user["resume_decision"] != "yes":
        return jsonify(error="Please confirm that you want a resume first."), 403
    qualified, targets = qualification(g.user)
    last = query("SELECT parsed_json FROM resumes WHERE user_id = ? ORDER BY id DESC LIMIT 1",
                 (g.user["id"],), one=True)
    p = json.loads(last["parsed_json"]) if last else {}
    target_role = ", ".join(t["title"] for t in targets if t["qualified"]) or (targets[0]["title"] if targets else "")
    skills = user_skills()
    summary = p.get("summary") or (
        f"Motivated {target_role or 'professional'} with hands-on skills in "
        f"{', '.join(skills[:6])}. Quick learner who recently completed a focused upskilling plan "
        f"and is ready to contribute from day one.")
    return jsonify(name=g.user["name"], email=g.user["email"], phone=g.user["phone"] or p.get("phone", ""),
                   location="", linkedin="", target_role=target_role, summary=summary, skills=skills,
                   experience=p.get("experience", ""), projects=p.get("projects", ""),
                   education=p.get("education", ""), certifications=p.get("certifications", ""),
                   qualified=qualified)


@app.post("/api/resume-builder/generate")
@login_required()
def resume_generate():
    if g.user["resume_decision"] != "yes":
        return jsonify(error="Please confirm that you want a resume first."), 403
    d = body()
    if isinstance(d.get("skills"), str):
        d["skills"] = split_skills(d["skills"])
    if not (d.get("name") or "").strip():
        return jsonify(error="Name is required."), 400
    pdf = build_resume_pdf(d)
    log("ats_resume_generated", d.get("target_role", ""))
    safe = re.sub(r"[^A-Za-z0-9]+", "_", d["name"]).strip("_") or "Resume"
    return send_file(io.BytesIO(pdf), mimetype="application/pdf", as_attachment=True,
                     download_name=f"{safe}_ATS_Resume.pdf")


# ---------------------------------------------------------------------------
# Help desk: bot + tickets
# ---------------------------------------------------------------------------
@app.post("/api/chat")
@login_required()
def chat():
    faqs = query("SELECT * FROM faqs ORDER BY id")
    return jsonify(chatbot.reply(body().get("message"), faqs, get_setting("bot_name", "SkillBot")))


@app.get("/api/tickets")
@login_required()
def my_tickets():
    return jsonify(tickets=query("SELECT * FROM tickets WHERE user_id = ? ORDER BY id DESC", (g.user["id"],)))


@app.post("/api/tickets")
@login_required()
def new_ticket():
    d = body()
    subject, message = (d.get("subject") or "").strip(), (d.get("message") or "").strip()
    if not subject or not message:
        return jsonify(error="Please fill in the subject and message."), 400
    query("INSERT INTO tickets (user_id, subject, message, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
          (g.user["id"], subject[:150], message[:3000], now(), now()), commit=True)
    log("ticket_created", subject)
    return jsonify(message="Ticket sent. The admin will reply soon."), 201


# ---------------------------------------------------------------------------
# ADMIN PANEL  (only for role = 'admin')
# ---------------------------------------------------------------------------
def count(table, where="", params=()):
    return query(f"SELECT COUNT(*) AS n FROM {table} {where}", params, one=True)["n"]


@app.get("/api/admin/stats")
@login_required(admin=True)
def admin_stats():
    users = query("SELECT * FROM users")
    qualified_users = sum(1 for u in users if qualification(u)[0])
    days = Counter(u["created_at"][:10] for u in users)
    last7 = [(datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    top_missing = query("SELECT skill, COUNT(*) AS n FROM skill_tracker WHERE status != 'learned' "
                        "GROUP BY skill ORDER BY n DESC LIMIT 8")
    top_liked = query("SELECT j.title, j.company, COUNT(*) AS n FROM liked_jobs l JOIN jobs j ON j.id = l.job_id "
                      "GROUP BY j.id, j.title, j.company ORDER BY n DESC LIMIT 5")
    return jsonify(
        users=len(users), admins=sum(1 for u in users if u["role"] == "admin"),
        blocked=sum(1 for u in users if u["is_blocked"]),
        resumes=count("resumes"), jobs=count("jobs"), likes=count("liked_jobs"),
        targets=count("target_jobs"), open_tickets=count("tickets", "WHERE status = 'open'"),
        qualified=qualified_users, resumes_generated=count("activity", "WHERE action = 'ats_resume_generated'"),
        signups=[{"day": d, "n": days.get(d, 0)} for d in last7],
        top_missing=top_missing, top_liked=top_liked)


@app.get("/api/admin/users")
@login_required(admin=True)
def admin_users():
    out = []
    for u in query("SELECT * FROM users ORDER BY id DESC"):
        info = public_user(u)
        info["liked"] = count("liked_jobs", "WHERE user_id = ?", (u["id"],))
        info["tracker"] = count("skill_tracker", "WHERE user_id = ?", (u["id"],))
        info["learned"] = count("skill_tracker", "WHERE user_id = ? AND status = 'learned'", (u["id"],))
        info["qualified"] = qualification(u)[0]
        info["is_main_admin"] = u["email"] == ADMIN_EMAIL
        out.append(info)
    return jsonify(users=out)


@app.put("/api/admin/users/<int:user_id>")
@login_required(admin=True)
def admin_update_user(user_id):
    u = query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
    if not u:
        return jsonify(error="User not found."), 404
    if u["email"] == ADMIN_EMAIL:
        return jsonify(error="The main admin account can't be changed."), 403
    d = body()
    if "role" in d and d["role"] in ("user", "admin"):
        query("UPDATE users SET role = ? WHERE id = ?", (d["role"], user_id), commit=True)
    if "is_blocked" in d:
        query("UPDATE users SET is_blocked = ? WHERE id = ?", (1 if d["is_blocked"] else 0, user_id), commit=True)
    log("admin_user_updated", f"{u['email']} {json.dumps(d)}")
    return jsonify(ok=True)


@app.delete("/api/admin/users/<int:user_id>")
@login_required(admin=True)
def admin_delete_user(user_id):
    u = query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
    if not u:
        return jsonify(error="User not found."), 404
    if u["email"] == ADMIN_EMAIL or u["id"] == g.user["id"]:
        return jsonify(error="You can't delete this account."), 403
    for table in ("resumes", "liked_jobs", "target_jobs", "skill_tracker", "password_resets", "tickets"):
        query(f"DELETE FROM {table} WHERE user_id = ?", (user_id,), commit=True)
    query("DELETE FROM users WHERE id = ?", (user_id,), commit=True)
    log("admin_user_deleted", u["email"])
    return jsonify(ok=True)


@app.post("/api/admin/users/<int:user_id>/reset-link")
@login_required(admin=True)
def admin_send_reset(user_id):
    u = query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)
    if not u:
        return jsonify(error="User not found."), 404
    result = send_reset_link(u)
    result["message"] = f"Reset link sent to {u['email']}." if result["sent"] else \
        "Email is not configured, so the link was not emailed."
    return jsonify(result)


@app.get("/api/admin/jobs")
@login_required(admin=True)
def admin_jobs():
    rows = query("SELECT * FROM jobs ORDER BY id DESC")
    for r in rows:
        r["likes"] = count("liked_jobs", "WHERE job_id = ?", (r["id"],))
    return jsonify(jobs=rows)


def _job_fields(d):
    fields = {k: (d.get(k) or "").strip() for k in ("title", "company", "location", "job_type", "salary", "description")}
    skills = d.get("skills")
    if isinstance(skills, str):
        skills = split_skills(skills)
    fields["skills"] = ", ".join(canonical_skill(s) for s in (skills or []) if s.strip())
    return fields


@app.post("/api/admin/jobs")
@login_required(admin=True)
def admin_add_job():
    f = _job_fields(body())
    if not f["title"] or not f["company"] or not f["skills"]:
        return jsonify(error="Title, company and skills are required."), 400
    query("INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) "
          "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
          (f["title"], f["company"], f["location"], f["job_type"], f["salary"], f["skills"], f["description"], now()),
          commit=True)
    log("admin_job_added", f["title"])
    return jsonify(ok=True), 201


@app.put("/api/admin/jobs/<int:job_id>")
@login_required(admin=True)
def admin_edit_job(job_id):
    f = _job_fields(body())
    if not f["title"] or not f["company"] or not f["skills"]:
        return jsonify(error="Title, company and skills are required."), 400
    query("UPDATE jobs SET title=?, company=?, location=?, job_type=?, salary=?, skills=?, description=? WHERE id=?",
          (f["title"], f["company"], f["location"], f["job_type"], f["salary"], f["skills"], f["description"], job_id),
          commit=True)
    log("admin_job_edited", f["title"])
    return jsonify(ok=True)


@app.delete("/api/admin/jobs/<int:job_id>")
@login_required(admin=True)
def admin_delete_job(job_id):
    query("DELETE FROM liked_jobs WHERE job_id = ?", (job_id,), commit=True)
    query("DELETE FROM jobs WHERE id = ?", (job_id,), commit=True)
    log("admin_job_deleted", str(job_id))
    return jsonify(ok=True)


@app.get("/api/admin/tickets")
@login_required(admin=True)
def admin_tickets():
    rows = query("SELECT t.*, u.name, u.email FROM tickets t JOIN users u ON u.id = t.user_id "
                 "ORDER BY CASE WHEN t.status = 'open' THEN 0 ELSE 1 END, t.id DESC")
    return jsonify(tickets=rows)


@app.put("/api/admin/tickets/<int:ticket_id>")
@login_required(admin=True)
def admin_reply_ticket(ticket_id):
    d = body()
    status = d.get("status") if d.get("status") in ("open", "answered", "closed") else "answered"
    query("UPDATE tickets SET admin_reply = ?, status = ?, updated_at = ? WHERE id = ?",
          ((d.get("reply") or "").strip(), status, now(), ticket_id), commit=True)
    log("admin_ticket_replied", str(ticket_id))
    return jsonify(ok=True)


@app.get("/api/admin/faqs")
@login_required(admin=True)
def admin_faqs():
    return jsonify(faqs=query("SELECT * FROM faqs ORDER BY id"))


@app.post("/api/admin/faqs")
@login_required(admin=True)
def admin_add_faq():
    d = body()
    if not all((d.get(k) or "").strip() for k in ("question", "answer", "keywords")):
        return jsonify(error="Question, answer and keywords are required."), 400
    query("INSERT INTO faqs (keywords, question, answer) VALUES (?, ?, ?)",
          (d["keywords"].strip(), d["question"].strip(), d["answer"].strip()), commit=True)
    return jsonify(ok=True), 201


@app.put("/api/admin/faqs/<int:faq_id>")
@login_required(admin=True)
def admin_edit_faq(faq_id):
    d = body()
    query("UPDATE faqs SET keywords = ?, question = ?, answer = ? WHERE id = ?",
          (d.get("keywords", ""), d.get("question", ""), d.get("answer", ""), faq_id), commit=True)
    return jsonify(ok=True)


@app.delete("/api/admin/faqs/<int:faq_id>")
@login_required(admin=True)
def admin_delete_faq(faq_id):
    query("DELETE FROM faqs WHERE id = ?", (faq_id,), commit=True)
    return jsonify(ok=True)


@app.get("/api/admin/settings")
@login_required(admin=True)
def admin_settings():
    return jsonify(settings={r["key"]: r["value"] for r in query("SELECT * FROM settings")})


@app.put("/api/admin/settings")
@login_required(admin=True)
def admin_save_settings():
    for key, value in body().items():
        if query("SELECT key FROM settings WHERE key = ?", (key,), one=True):
            query("UPDATE settings SET value = ? WHERE key = ?", (str(value), key), commit=True)
    log("admin_settings_changed", json.dumps(body())[:300])
    return jsonify(ok=True)


@app.get("/api/admin/system")
@login_required(admin=True)
def admin_system():
    tables = ["users", "resumes", "jobs", "liked_jobs", "target_jobs", "skill_tracker",
              "tickets", "faqs", "activity", "password_resets"]
    uptime = int(time.time() - STARTED_AT)
    routes = sorted(f"{','.join(sorted(r.methods - {'HEAD', 'OPTIONS'}))} {r.rule}"
                    for r in app.url_map.iter_rules() if r.rule.startswith("/api"))
    return jsonify(
        version=VERSION, python=platform.python_version(), platform=platform.platform(),
        database="PostgreSQL (Supabase)" if IS_POSTGRES else "SQLite (local file)",
        email_mode=mail_mode(), admin_email=ADMIN_EMAIL, frontend_url=FRONTEND_URL,
        server_time=now(), uptime=f"{uptime // 3600}h {uptime % 3600 // 60}m {uptime % 60}s",
        tables={t: count(t) for t in tables}, routes=routes,
        skills_known=len(SKILLS), roles_known=len(ROLES))


@app.get("/api/admin/activity")
@login_required(admin=True)
def admin_activity():
    rows = query("SELECT a.*, u.email FROM activity a LEFT JOIN users u ON u.id = a.user_id "
                 "ORDER BY a.id DESC LIMIT 200")
    return jsonify(activity=rows)


@app.delete("/api/admin/activity")
@login_required(admin=True)
def admin_clear_activity():
    query("DELETE FROM activity", commit=True)
    log("admin_activity_cleared")
    return jsonify(ok=True)


@app.post("/api/admin/test-email")
@login_required(admin=True)
def admin_test_email():
    to = (body().get("to") or g.user["email"]).strip()
    sent = send_email(to, "SkillBridge test email",
                      "<p>✅ Email is working for <b>SkillBridge</b>.</p>", "Email is working for SkillBridge.")
    import mailer
    return jsonify(sent=sent, mode=mail_mode(), detail=mailer.LAST_ERROR,
                   message="Test email sent!" if sent else "Email not sent: " + (mailer.LAST_ERROR or "email is not set up."))


@app.get("/api/admin/export")
@login_required(admin=True)
def admin_export():
    data = {}
    for t in ("users", "resumes", "jobs", "liked_jobs", "target_jobs", "skill_tracker", "tickets", "faqs", "settings"):
        rows = query(f"SELECT * FROM {t}")
        for r in rows:
            r.pop("password_hash", None)
            r.pop("raw_text", None)
        data[t] = rows
    log("admin_export")
    return send_file(io.BytesIO(json.dumps(data, indent=2, default=str).encode()), mimetype="application/json",
                     as_attachment=True, download_name=f"skillbridge_export_{now()[:10]}.json")


# ---------------------------------------------------------------------------
# Errors + serving the frontend locally (so you only need ONE command to test)
# ---------------------------------------------------------------------------
@app.errorhandler(413)
def too_large(_e):
    return jsonify(error="File is too big."), 413


@app.errorhandler(404)
def not_found(_e):
    return jsonify(error="Not found."), 404


@app.errorhandler(500)
def server_error(_e):
    return jsonify(error="Something went wrong on the server."), 500


@app.get("/")
@app.get("/<path:path>")
def frontend(path="index.html"):
    if os.path.isfile(os.path.join(FRONTEND_DIR, path)):
        return send_from_directory(FRONTEND_DIR, path)
    return jsonify(error="Not found."), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)
