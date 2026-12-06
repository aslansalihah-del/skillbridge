# SkillBridge — Presentation & Viva Notes

## 1. One-line introduction
> "SkillBridge is a web app that reads a student's resume, matches them with jobs, tells them exactly
> which skills they are missing for their dream job, tracks their learning, and finally generates an
> ATS-friendly resume once they are qualified."

## 2. Demo script (5–7 minutes)
1. **Landing page** → show the black + matte green design, toggle **dark / light** mode.
2. **Sign up** as a new user.
3. **Dashboard → upload `sample_resume.pdf`** → skills appear as tags (Python, Excel, HTML, CSS…).
4. **Jobs** → show match % circles, ✓ / ✕ skills, filters. **Like** 2–3 Data Analyst jobs.
5. **Dashboard** → "Skills you should learn" (SQL appears first because all liked jobs need it) + recommendations.
6. **Dream Job** → type *Data Analyst* → show: skills needed, **2 skills to learn**, **1 skill to develop**,
   learning links → click **Save & add to tracker**.
7. **Skill Tracker** → mark each skill as **Learned** → progress reaches 100% →
   **"You're qualified"** → click **Yes** → confirm details → download the **ATS-friendly resume**.
8. **Help** → ask the bot "how do I reset my password" → raise a ticket.
9. **Forgot password** → show the reset email arriving in Gmail.
10. **Log in as admin** → Overview stats → reply to the ticket → Developer tab (system info, API list, activity log)
    → open **Supabase Table Editor** to show the data saved live.

## 3. Viva questions & answers

**Q: What is the architecture of your project?**
A: Three tiers. Frontend in HTML/CSS/JavaScript on Netlify, backend REST API in Python Flask on Render,
and a PostgreSQL database on Supabase. The frontend calls the backend using `fetch()` with JSON, and the
backend talks to the database with SQL.

**Q: Why Flask?**
A: It's a lightweight Python web framework — simple to learn, perfect for REST APIs, and Python has good
libraries for reading PDFs (pypdf) and creating PDFs (fpdf2).

**Q: How are passwords stored?**
A: Never as plain text. They are hashed with **bcrypt**, which adds a random salt and is slow by design,
so even if the database leaks the passwords can't easily be recovered.

**Q: How does login work after the user signs in?**
A: The server gives a **JWT (JSON Web Token)** signed with a secret key, valid for 7 days. The browser
sends it in the `Authorization` header with every request; the server verifies the signature to know who the user is.

**Q: How do you stop normal users from opening the admin panel?**
A: Two checks: the frontend hides the admin page for non-admins, and — more importantly — every admin API
route uses `@login_required(admin=True)`, which checks the user's role in the database and returns 403 if not admin.

**Q: How does forgot password work?**
A: We generate a random one-time token, store only its **SHA-256 hash** with a 30-minute expiry, and email a
link containing the token through Gmail. When the user opens the link and sets a new password, the token is
marked used so it can't be reused. The same message is shown whether or not the email exists, so attackers can't
discover registered emails.

**Q: How do you extract skills from a resume?**
A: `pypdf` extracts the text from the PDF. Then we search it for ~100 known skills and their alternative
spellings (e.g. "ReactJS" → React) using **regular expressions with whole-word matching**, so "Java" doesn't
match inside "JavaScript".

**Q: Which resume formats can users upload?**
A: PDF, Word (.docx and old .doc), .odt, .rtf, .txt, and images (PNG, JPG, WEBP, HEIC) or scanned PDFs.
Text files are read directly; images go through **OCR** (Optical Character Recognition) using RapidOCR,
a free engine that runs inside our Python server — no paid API.

**Q: How is the match percentage calculated?**
A: `match % = (number of job skills the user has ÷ total skills the job requires) × 100`.

**Q: How do you decide the 2 skills to learn and 1 to develop?**
A: Each role in our knowledge base lists its skills in order of importance. The **first two required skills the
user doesn't have** are "skills to learn"; the **most important required skill they already have** is "skill to develop further".

**Q: What if the user types a job title with a spelling mistake?**
A: We try an exact match, then aliases (e.g. "SDE" → Software Developer), then **difflib** fuzzy matching for
spelling mistakes, and finally search job titles in the database.

**Q: When is a user "qualified"?**
A: When they have every skill required by every dream job they saved. Marking a tracker skill as *Learned* adds
it to their skills, and the server re-checks qualification.

**Q: What is an ATS-friendly resume?**
A: ATS = Applicant Tracking System, software companies use to scan resumes. An ATS-friendly resume uses a
single column, standard headings (Summary, Skills, Experience, Education), a plain font, simple bullets and real
text — no tables, images, icons or graphics that the software can't read. Ours is generated only after the user
clicks **Yes** and confirms their details.

**Q: How does the chatbot work? Is it AI?**
A: It's a **rule-based** bot. It removes common words from the question and compares the remaining words with
the keywords of each FAQ stored in the database; the FAQ with the most matching words is the answer. If nothing
matches, it suggests raising a ticket. The admin can add new answers from the admin panel.

**Q: What tables are in your database?**
A: users, resumes, jobs, liked_jobs, target_jobs (dream jobs), skill_tracker, tickets, faqs, settings,
password_resets and activity.

**Q: What is CORS and why did you need it?**
A: Cross-Origin Resource Sharing. The frontend (netlify.app) and backend (onrender.com) are on different
domains, so the backend must explicitly allow the browser to call it. We use `flask-cors`.

**Q: What is maintenance mode?**
A: An admin setting stored in the `settings` table. When it's on, every API request from a non-admin user
returns HTTP 503, so the admin can update things safely.

**Q: Why does the site take time to load the first time?**
A: Render's free plan puts the backend to sleep after 15 minutes of no use; the first request wakes it up (~40 s).

**Q: How do you protect against SQL injection?**
A: All queries use **parameterised queries** (`?` placeholders), so user input is never pasted directly into SQL.

**Q: Future scope?**
A: AI resume feedback, live job APIs, job alerts by email/WhatsApp, course progress tracking and a mobile app.
