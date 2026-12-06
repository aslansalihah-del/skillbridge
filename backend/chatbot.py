"""
chatbot.py
-----------
The help-desk bot ("SkillBot"). It is a simple rule-based bot:
  1. Split the user's message into words (remove common words like "the", "how").
  2. Compare those words with the keywords of every FAQ stored in the database.
  3. Reply with the FAQ that shares the most words. If nothing matches, suggest a ticket.
The admin can add / edit FAQs from the Admin panel, so the bot "learns" new answers.
"""
import re

STOP_WORDS = {"a", "an", "the", "is", "are", "i", "my", "me", "to", "do", "does", "how", "what",
              "can", "of", "in", "on", "for", "and", "or", "it", "this", "that", "you", "your",
              "please", "with", "be", "am", "was", "where", "why", "when", "which", "get", "there"}

GREETINGS = {"hi", "hello", "hey", "hai", "hii", "helo", "good morning", "good evening"}
THANKS = {"thanks", "thank you", "thx", "ty", "ok thanks", "great"}


def tokens(text):
    words = re.findall(r"[a-z0-9%+#]+", (text or "").lower())
    return {w.rstrip("s") if len(w) > 3 else w for w in words if w not in STOP_WORDS}


def reply(message, faqs, bot_name="SkillBot"):
    msg = (message or "").strip().lower()
    if not msg:
        return {"answer": "Please type a question 🙂", "matched": False}
    if msg in GREETINGS or msg.rstrip("!") in GREETINGS:
        return {"answer": f"Hi! I'm {bot_name}. Ask me about resumes, job matching, "
                          "the skill tracker, passwords or anything else.",
                "matched": True, "suggestions": [f["question"] for f in faqs[:4]]}
    if msg in THANKS:
        return {"answer": "You're welcome! Good luck with your job search 🚀", "matched": True}

    words = tokens(msg)
    best, best_score = None, 0
    for f in faqs:
        keys = tokens(f["keywords"]) | tokens(f["question"])
        score = len(words & keys)
        if score > best_score:
            best, best_score = f, score

    if best and best_score >= 1:
        return {"answer": best["answer"], "matched": True, "question": best["question"]}
    return {"answer": "Sorry, I couldn't find an answer to that. You can raise a ticket below "
                      "and the admin will reply to you.",
            "matched": False,
            "suggestions": [f["question"] for f in faqs[:4]]}
