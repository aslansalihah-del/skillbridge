# SkillBridge
### Resume-Based Job Matching & Skill Gap Tracker

> *Bridge the gap between your resume and your dream job.*

SkillBridge is a web application that reads a user's resume, matches them with jobs, shows which
skills they are missing, tracks their learning progress and — once they are qualified — offers to
generate an **ATS-friendly resume**.

---

## 1. Problem statement
Students and job seekers often don't know:
- which jobs actually fit their current skills,
- what to learn next to get the job they really want, and
- whether their resume will pass company resume-scanning software (ATS).

## 2. Objectives
1. Extract skills automatically from an uploaded resume (PDF).
2. Show a **match %** for every job and highlight missing skills.
3. Let users enter any **dream job** and get a personal learning plan.
4. **Track** each user's skill progress and tell them when they are qualified.
5. Generate an **ATS-friendly resume** — only if the user approves.
6. Provide a **help desk bot**, **forgot-password via Gmail** and a full **admin panel**.

---

## 3. Features

| # | Feature | Description |
|---|---|---|
| 1 | Sign up / Log in | Secure accounts (bcrypt-hashed passwords, JWT login tokens) |
| 2 | Forgot password | Reset link sent to the user's Gmail, valid 30 minutes, single use |
| 3 | Resume upload (any format) | PDF, Word (.docx/.doc), .odt, .rtf, .txt **and photos/screenshots** (PNG, JPG, WEBP, HEIC…) and scanned PDFs via OCR. Skills, name, email, phone and sections are extracted |
| 4 | Skill profile | Detected skills shown as tags; user can add/remove skills |
| 5 | Job matching | 40 jobs with match %, ✓ skills you have, ✕ skills you need; search & filters |
| 6 | Like jobs | Saved per user in the database |
| 7 | Suggestions | "Skills you should learn" (from liked jobs) + recommended jobs |
| 8 | Dream Job | Type any job → skills needed, **2 skills to learn**, **1 existing skill to develop further**, and where to learn them |
| 9 | Skill Tracker | Missing skills tracked per user (To learn → Learning → Learned) with progress bar |
| 10 | Qualified + ATS resume | When all skills are learned the user is told they're qualified and asked **Yes / Skip**; on Yes they confirm their details and download an ATS-friendly PDF |
| 11 | Help desk | SkillBot (FAQ chatbot) + support tickets answered by the admin |
| 12 | Dark / light theme | Toggle on every page, remembered in the browser |
| 13 | Admin panel | Stats, users, jobs, tickets, bot answers, site settings and developer tools |

### Admin panel (login: `abdulbasithyahiya05@gmail.com`)
- **Overview** – users, resumes, likes, qualified users, open tickets, sign-ups chart, most-needed skills, most-liked jobs
- **Users** – search, make admin / user, block / unblock, send password reset, delete
- **Jobs** – add, edit, delete job listings
- **Help tickets** – read and reply to user tickets
- **Bot answers** – add / edit / delete what the help-desk bot knows
- **Site settings** – maintenance mode, allow sign-ups, announcement banner, max resume size, bot name
- **Developer** – system info, database table sizes, email status + test email, full API list,
  activity log, export all data (JSON), clear log

> The account with this email automatically becomes **admin** when it signs up. The main admin can't be blocked, demoted or deleted.

---

## 4. Technology stack

| Layer | Technology | Hosting |
|---|---|---|
| Frontend | HTML, CSS, JavaScript (no framework) | Netlify |
| Backend | Python 3 + Flask (REST API) | Render |
| Database | PostgreSQL | Supabase |
| Libraries | bcrypt, PyJWT, pypdf + pypdfium2 (PDFs), olefile (old Word), RapidOCR + Pillow (photos), fpdf2 (create PDFs), psycopg2, flask-cors | |
| Email | Gmail (SMTP app password or Google Apps Script) | |

## 5. Architecture

```
  User's browser
       │  https://<your-site>.netlify.app
       ▼
 ┌──────────────┐   fetch() + JSON    ┌────────────────────┐   SQL    ┌─────────────────┐
 │  FRONTEND    │ ──────────────────► │  BACKEND (Python)  │ ───────► │   DATABASE      │
 │ HTML/CSS/JS  │ ◄────────────────── │  Flask REST API    │ ◄─────── │  PostgreSQL     │
 │  (Netlify)   │                     │  (Render)          │          │  (Supabase)     │
 └──────────────┘                     └─────────┬──────────┘          └─────────────────┘
                                                │ reset emails
                                                ▼
                                              Gmail
```

## 6. Database design (ER summary)

```
users (id PK, name, email UNIQUE, password_hash, role, phone, skills, is_blocked, resume_decision, created_at)
  │
  ├──< resumes        (id PK, user_id FK, file_name, raw_text, parsed_json, skills, uploaded_at)
  ├──< liked_jobs     (id PK, user_id FK, job_id FK ──> jobs.id, liked_at)
  ├──< target_jobs    (id PK, user_id FK, title, required_skills, created_at)        -- dream jobs
  ├──< skill_tracker  (id PK, user_id FK, skill, source, status, added_at, updated_at)
  ├──< tickets        (id PK, user_id FK, subject, message, status, admin_reply, ...)
  ├──< password_resets(id PK, user_id FK, token_hash, expires_at, used)
  └──< activity       (id PK, user_id FK, action, details, created_at)

jobs     (id PK, title, company, location, job_type, salary, skills, description, created_at)
faqs     (id PK, keywords, question, answer)          -- help-desk bot knowledge
settings (key PK, value)                               -- admin site settings
```
Full SQL: [`backend/schema.sql`](backend/schema.sql)

## 7. How the logic works (simple rules)

**Reading the file** (`file_reader.py`) – PDF text is read with pypdf; Word .docx/.odt files are zip
files whose text lives in XML; old .doc files are read through their "piece table"; RTF codes are
stripped; photos and scanned PDFs go through **OCR** (RapidOCR, a free engine running inside the server).

**Skill detection** – the resume text is searched for ~100 known skills and their spellings
(e.g. "reactjs" → React) using whole-word matching (`skills_data.py`, `resume_parser.py`).

**Match %**
```
match % = (job skills the user has ÷ total skills the job needs) × 100
```

**Skills you should learn** – count every missing skill across the user's liked jobs; the most common come first.

**Recommended jobs** – `score = 0.7 × match % + 0.3 × similarity to liked jobs`.

**Dream job analysis** – the typed title is matched to a known role (exact name → alias → spelling
correction → job titles in the database). Each role lists skills in order of importance, so:
- *skills to learn (2)* = the first 2 required skills the user is missing
- *skill to develop further (1)* = the most important required skill the user already has

**Qualified** – a user is qualified when they have every skill of every dream job they saved.
Marking a tracker skill as *Learned* adds it to their profile.

**ATS-friendly resume** – one column, standard headings, Helvetica font, plain "-" bullets, no
tables / images / graphics, real text (not an image) → readable by Applicant Tracking Systems.
It is generated **only after the user clicks "Yes"** and confirms their details.

**Help-desk bot** – removes common words from the question and replies with the FAQ that shares the
most keywords; if nothing matches it suggests raising a ticket.

## 8. API endpoints (main ones)

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/signup` · `/api/auth/login` | Create account / log in |
| POST | `/api/auth/forgot` · `/api/auth/reset` | Forgot password via Gmail |
| GET/PUT | `/api/me` | Profile & skills |
| POST | `/api/resume` | Upload + parse resume |
| GET | `/api/jobs` | Jobs with match % (filters: q, location, type, min_match) |
| POST/DELETE | `/api/jobs/<id>/like` | Like / unlike |
| GET | `/api/liked` · `/api/suggestions` | Liked jobs, skills to learn, recommendations |
| POST | `/api/target/analyze` · `/api/target` | Analyze / save dream job |
| GET/POST/PUT/DELETE | `/api/tracker` | Skill tracker |
| POST | `/api/resume-builder/decision` | Yes / Skip |
| GET/POST | `/api/resume-builder/prefill` · `/generate` | Confirm details + download ATS PDF |
| POST | `/api/chat` · GET/POST `/api/tickets` | Help desk |
| * | `/api/admin/...` | Admin panel (stats, users, jobs, tickets, faqs, settings, system, activity, export, test-email) |

## 9. Project structure

```
skillbridge/
├── frontend/                 ← deployed to Netlify
│   ├── index.html            landing page
│   ├── login.html  signup.html  forgot.html  reset.html
│   ├── dashboard.html        profile, resume upload, skills, suggestions
│   ├── jobs.html             job list with match %
│   ├── dream.html            dream job analysis
│   ├── tracker.html          skill tracker + ATS resume
│   ├── help.html             bot + tickets
│   ├── admin.html            admin panel
│   ├── css/style.css         black + matte green theme (dark/light)
│   ├── js/config.js          ← backend URL goes here
│   └── js/common.js, dashboard.js, dream.js, tracker.js, admin.js
├── backend/                  ← deployed to Render
│   ├── app.py                Flask API (all routes)
│   ├── db.py                 database connection + tables
│   ├── auth.py               passwords, tokens, admin check
│   ├── resume_parser.py      read PDF + detect skills
│   ├── matcher.py            match %, suggestions, dream-job analysis
│   ├── resume_builder.py     ATS-friendly PDF
│   ├── chatbot.py            help-desk bot
│   ├── mailer.py             Gmail emails
│   ├── skills_data.py        skills, roles, learning resources
│   ├── seed_data.py          sample jobs, FAQs, settings
│   ├── schema.sql            database tables (for the report / Supabase)
│   ├── requirements.txt      Python packages
│   └── .env.example          settings template
├── sample_resume.pdf         demo resume for the presentation
├── example_ats_resume.pdf    example of a generated ATS resume
├── DEPLOY.md                 step-by-step hosting guide
└── VIVA_NOTES.md             presentation script + viva Q&A
```

## 10. Run it on your computer

```powershell
cd skillbridge\backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open **http://127.0.0.1:5000** — the backend also serves the frontend locally, so one command is enough.
Without a `DATABASE_URL` it uses a local SQLite file, and reset emails are shown on screen instead of sent.

## 11. Future scope
- AI-powered resume feedback and interview questions
- Live job listings from job-portal APIs (LinkedIn, Naukri, Indeed)
- Email / WhatsApp alerts for new matching jobs
- Course progress synced from Coursera / YouTube
- Mobile app (Flutter)
