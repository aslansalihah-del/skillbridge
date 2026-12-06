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


def send_email(to, subject, html, text=""):
    """Returns True if the email was sent, False if it was only printed / failed."""
    mode = mail_mode()
    try:
        if mode == "apps_script":
            body = json.dumps({"secret": os.getenv("GMAIL_SCRIPT_SECRET", ""), "to": to,
                               "subject": subject, "html": html, "text": text or subject}).encode()
            req = urllib.request.Request(os.getenv("GMAIL_SCRIPT_URL"), data=body,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return b"ok" in resp.read().lower()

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
        print(f"[mailer] failed to send via {mode}: {e}")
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
