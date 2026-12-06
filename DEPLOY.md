# Deploying SkillBridge (all free)

```
Frontend (HTML/CSS/JS) → Netlify      Backend (Python Flask) → Render      Database (PostgreSQL) → Supabase
```
Do the steps **in this order**. Total time: about 20 minutes.

---

## Step 0 — Put the project on GitHub
1. Create a free account at **github.com** → **New repository** → name it `skillbridge` → Create.
2. In a terminal inside the `skillbridge` folder:
   ```powershell
   git init
   git add .
   git commit -m "SkillBridge project"
   git branch -M main
   git remote add origin https://github.com/<your-username>/skillbridge.git
   git push -u origin main
   ```
   (`.gitignore` already stops your `.env` file and local database from being uploaded.)

---

## Step 1 — Database on Supabase
1. Sign up at **supabase.com** → **New project**. Pick a name, set a **database password** (save it!), choose a region near you (e.g. Mumbai).
2. Wait ~2 minutes for it to finish setting up.
3. *(Optional, for the report)* open **SQL Editor** → paste `backend/schema.sql` → **Run**.
   The backend also creates the tables automatically on first start, so this is not required.
4. Click **Connect** (top of the project page) → **Connection string** → choose **Session pooler**
   (this one works with Render). Copy it. It looks like:
   ```
   postgresql://postgres.abcdefgh:[YOUR-PASSWORD]@aws-0-ap-south-1.pooler.supabase.com:5432/postgres
   ```
   Replace `[YOUR-PASSWORD]` with your database password. If the password has symbols like `@ # /`,
   choose a simpler password (letters + numbers) to avoid problems.

---

## Step 2 — Email (Gmail) for "Forgot password"
Render's free plan blocks normal email ports, so use **Option A** online.

### Option A — Google Apps Script (recommended, works on Render)
1. Open **script.google.com** while logged in to the Gmail account that should send emails → **New project**.
2. Delete everything and paste:
   ```javascript
   const SECRET = "choose-any-secret-word";   // same value as GMAIL_SCRIPT_SECRET on Render

   function doPost(e) {
     const data = JSON.parse(e.postData.contents);
     if (data.secret !== SECRET) return ContentService.createTextOutput("denied");
     MailApp.sendEmail({ to: data.to, subject: data.subject, htmlBody: data.html,
                         body: data.text, name: "SkillBridge" });
     return ContentService.createTextOutput("ok");
   }
   ```
3. **Deploy → New deployment → ⚙ → Web app**. *Execute as:* **Me**. *Who has access:* **Anyone**. Click **Deploy**.
4. Click **Authorize access** and allow it (choose your account → Advanced → Go to project → Allow).
5. Copy the **Web app URL** (ends with `/exec`). You'll paste it into Render as `GMAIL_SCRIPT_URL`.

### Option B — Gmail App Password (good for testing on your own PC)
1. Turn on **2-Step Verification** for the Google account.
2. Go to **myaccount.google.com/apppasswords** → create an app password named "SkillBridge" → copy the 16 letters.
3. Put `GMAIL_USER=yourgmail@gmail.com` and `GMAIL_APP_PASSWORD=the16letters` in `backend/.env`.

---

## Step 3 — Backend on Render
1. Sign up at **render.com** with GitHub → **New + → Web Service** → pick your `skillbridge` repo.
2. Fill in:
   | Setting | Value |
   |---|---|
   | Root Directory | `backend` |
   | Runtime | Python 3 |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn app:app` |
   | Instance Type | **Free** |
3. **Environment Variables** → add:
   | Key | Value |
   |---|---|
   | `PYTHON_VERSION` | `3.12.10` |
   | `DATABASE_URL` | the Supabase connection string from Step 1 |
   | `JWT_SECRET` | any long random text, e.g. `sb-8f3k2-very-long-random-91xq` |
   | `ADMIN_EMAIL` | `abdulbasithyahiya05@gmail.com` |
   | `FRONTEND_URL` | your Netlify address (e.g. `https://skillbridge-xyz.netlify.app`) — you can fill this in after Step 4 |
   | `GMAIL_SCRIPT_URL` | the Apps Script web app URL |
   | `GMAIL_SCRIPT_SECRET` | the same secret word you wrote in the script |
4. Click **Create Web Service**. When it says **Live**, copy the URL (e.g. `https://skillbridge-api.onrender.com`).
5. Test it: open `https://skillbridge-api.onrender.com/api/health` → you should see `{"status": "ok", ...}`.

---

## Step 4 — Frontend on Netlify
1. Open `frontend/js/config.js` and change one line:
   ```js
   const BACKEND_URL = "https://skillbridge-api.onrender.com/api";
   ```
   Commit and push:
   ```powershell
   git add . ; git commit -m "Set backend URL" ; git push
   ```
2. Sign up at **netlify.com** with GitHub → **Add new site → Import an existing project → GitHub** → pick `skillbridge`.
3. Settings: **Base directory:** `frontend` · **Build command:** *(leave empty)* · **Publish directory:** `frontend`.
4. **Deploy**. You get a URL like `https://skillbridge-xyz.netlify.app`.
   Rename it under **Site configuration → Change site name** (e.g. `skillbridge-project.netlify.app`).
5. Go back to Render → Environment → set `FRONTEND_URL` to this Netlify URL (so reset emails link to it).

*If a Netlify site was already created for you and you received a "claim" link, open the link,
sign in and claim the site first; then you can connect it to GitHub under Site configuration → Build & deploy.*

---

## Step 5 — Create the admin account
Open your Netlify site → **Sign up** with `abdulbasithyahiya05@gmail.com` and choose a password.
That account automatically becomes **admin** and lands on the Admin panel.

---

## Before your presentation ⚠️
- Render's free backend **sleeps after 15 minutes**. Open the site **1–2 minutes before** you present
  (or open `/api/health`) so it's awake.
- Have `sample_resume.pdf` ready to upload in the demo.
- Check the Admin → Developer tab → "Send test email" to confirm Gmail works.

## Troubleshooting
| Problem | Fix |
|---|---|
| "Can't reach the server" | Backend is waking up — wait 40 s. Or `BACKEND_URL` in `config.js` is wrong. |
| Render log: `could not translate host name` / network error | Use the **Session pooler** connection string from Supabase. |
| Render log: `Set the JWT_SECRET environment variable` | Add `JWT_SECRET` in Render → Environment. |
| Reset email not received | Check spam; Admin → Developer → Send test email; make sure the Apps Script is deployed with access **Anyone**. |
| Resume shows 0 skills | The PDF is a scanned image. Use a text-based PDF (exported from Word/Google Docs). |
