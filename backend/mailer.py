"""
mailer.py
----------
Sends emails (password-reset links) through Gmail. Two ways are supported:

  1. Gmail SMTP with an "App Password"  -> set GMAIL_USER and GMAIL_APP_PASSWORD
     (works on your own PC and most hosts)
  2. Google Apps Script web app         -> set GMAIL_SCRIPT_URL and GMAIL_SCRIPT_SECRET
     (sends from your Gmail over HTTPS; use this on Render's free plan, which
      blocks normal email ports)

If neither is set, the email is printed in the server console instead (handy for testing).
"""
import json
import os
import smtplib
import urllib.request
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def mail_mode():
    if os.getenv("GMAIL_SCRIPT_URL"):
        return "apps_script"
    if os.getenv("GMAIL_USER") and os.getenv("GMAIL_APP_PASSWORD"):
        return "smtp"
    return "console"


LAST_ERROR = ""  # shown in Admin -> Developer when a test email fails


def send_email(to, subject, html, text=""):
    """Returns True if the email was sent, False if it was only printed / failed."""
    global LAST_ERROR
    LAST_ERROR = ""
    mode = mail_mode()
    try:
        if mode == "apps_script":
            url = os.getenv("GMAIL_SCRIPT_URL", "").strip()
            body = json.dumps({"secret": os.getenv("GMAIL_SCRIPT_SECRET", "").strip(), "to": to,
                               "subject": subject, "html": html, "text": text or subject}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                answer = resp.read().decode("utf-8", errors="ignore").strip()
            if answer.lower() == "ok":
                return True
            if answer.lower() == "denied":
                LAST_ERROR = ("The script refused the request: GMAIL_SCRIPT_SECRET on Render doesn't match "
                              "the SECRET word in the Apps Script code.")
            elif "accounts.google.com" in answer or "<html" in answer.lower():
                LAST_ERROR = ("Google showed a login/error page instead of running the script. In Apps Script "
                              "use Deploy -> Manage deployments -> make sure 'Who has access' is 'Anyone', and "
                              "that GMAIL_SCRIPT_URL is the Web app URL ending in /exec.")
            else:
                LAST_ERROR = "Unexpected reply from the script: " + answer[:150]
            print(f"[mailer] {LAST_ERROR}")
            return False

        if mode == "smtp":
            user = os.getenv("GMAIL_USER")
            msg = MIMEMultipart("alternative")
            msg["Subject"], msg["From"], msg["To"] = subject, f"SkillBridge <{user}>", to
            msg.attach(MIMEText(text or subject, "plain"))
            msg.attach(MIMEText(html, "html"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as server:
                server.login(user, os.getenv("GMAIL_APP_PASSWORD"))
                server.sendmail(user, [to], msg.as_string())
            return True
    except Exception as e:  # never crash the request because of email
        LAST_ERROR = f"{type(e).__name__}: {e}"
        if mode == "apps_script" and "404" in str(e):
            LAST_ERROR += " — GMAIL_SCRIPT_URL looks wrong; copy the Web app URL ending in /exec again."
        print(f"[mailer] failed to send via {mode}: {LAST_ERROR}")
        return False

    print(f"\n[mailer] (console mode) To: {to}\nSubject: {subject}\n{text or html}\n")
    return False


def reset_email(name, link):
    from html import escape
    name = escape(name)
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:480px">
      <h2 style="color:#3f7a5a">SkillBridge</h2>
      <p>Hi {name},</p>
      <p>We received a request to reset your password. Click the button below to choose a new one.
         This link expires in <b>30 minutes</b>.</p>
      <p><a href="{link}" style="background:#3f7a5a;color:#fff;padding:10px 18px;
            border-radius:6px;text-decoration:none">Reset password</a></p>
      <p style="color:#777;font-size:13px">If you didn't ask for this, you can ignore this email.</p>
    </div>"""
    text = f"Hi {name},\n\nReset your SkillBridge password (valid 30 minutes):\n{link}\n"
    return html, text
