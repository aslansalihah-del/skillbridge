"""
matcher.py
-----------
All the "smart" logic of SkillBridge, written as simple, explainable rules:
  1. match_job()        -> match % between a user and a job
  2. suggestions()      -> which skills to learn + recommended jobs
  3. find_role()        -> understand a job title the user typed
  4. analyze_target()   -> skills needed / 2 to learn / 1 to develop for a wanted job
"""
import difflib
from collections import Counter

from skills_data import ROLES, learning_links


def split_skills(text):
    """'Python, SQL , Git' -> ['Python', 'SQL', 'Git']"""
    return [s.strip() for s in (text or "").split(",") if s.strip()]


def lower_set(skills):
    return {s.lower() for s in skills}


# 1. Match % ------------------------------------------------------------------
def match_job(user_skills, job_skills):
    """match % = (job skills the user has / total job skills) x 100"""
    mine = lower_set(user_skills)
    have = [s for s in job_skills if s.lower() in mine]
    missing = [s for s in job_skills if s.lower() not in mine]
    percent = round(100 * len(have) / len(job_skills)) if job_skills else 0
    return {"match": percent, "have": have, "missing": missing}


# 2. Suggestions --------------------------------------------------------------
def suggestions(user_skills, all_jobs, liked_ids):
    """Skills to learn = the missing skills that appear most often in the user's liked jobs.
    Recommended jobs  = jobs not yet liked, ranked by 70% match + 30% similarity to liked jobs."""
    mine = lower_set(user_skills)
    liked = [j for j in all_jobs if j["id"] in liked_ids]

    missing_counter = Counter()
    for j in liked:
        for s in split_skills(j["skills"]):
            if s.lower() not in mine:
                missing_counter[s] += 1

    skills_to_learn = [
        {"skill": s, "count": c, "of": len(liked), "links": learning_links(s)}
        for s, c in missing_counter.most_common(6)
    ]

    liked_pool = lower_set(s for j in liked for s in split_skills(j["skills"]))
    recommended = []
    for j in all_jobs:
        if j["id"] in liked_ids:
            continue
        js = split_skills(j["skills"])
        m = match_job(user_skills, js)
        similarity = (100 * len(lower_set(js) & liked_pool) / len(js)) if (js and liked_pool) else 0
        score = 0.7 * m["match"] + 0.3 * similarity
        recommended.append({**j, **m, "score": round(score)})
    recommended.sort(key=lambda r: r["score"], reverse=True)
    return {"skills_to_learn": skills_to_learn, "recommended": recommended[:6]}


# 3. Understanding a typed job title -----------------------------------------
def find_role(title, all_jobs):
    """Return (role_name, required_skills) for whatever the user typed, or (None, [])."""
    t = " ".join((title or "").lower().split())
    if not t:
        return None, []

    names = {}  # lower-case name/alias -> role
    for role, info in ROLES.items():
        names[role.lower()] = role
        for a in info["aliases"]:
            names[a.lower()] = role

    # a) exact name / alias
    if t in names:
        role = names[t]
        return role, ROLES[role]["skills"]
    # b) the typed text contains a role name (e.g. "junior data analyst")
    for key in sorted(names, key=len, reverse=True):
        if len(key) >= 4 and key in t:
            role = names[key]
            return role, ROLES[role]["skills"]
    # c) spelling mistakes (e.g. "data analist")
    close = difflib.get_close_matches(t, list(names), n=1, cutoff=0.75)
    if close:
        role = names[close[0]]
        return role, ROLES[role]["skills"]
    # d) look at job titles in the database and collect their skills
    counter = Counter()
    matched_title = None
    for j in all_jobs:
        jt = j["title"].lower()
        if t in jt or jt in t:
            matched_title = matched_title or j["title"]
            counter.update(split_skills(j["skills"]))
    if counter:
        return matched_title, [s for s, _ in counter.most_common(7)]
    return None, []


# 4. Wanted-job analysis ------------------------------------------------------
def analyze_target(title, user_skills, all_jobs):
    role, required = find_role(title, all_jobs)
    if not role:
        return {"found": False, "title": title,
                "message": "Sorry, we don't know this role yet. Try a common title like "
                           "'Data Analyst' or 'Frontend Developer'.",
                "examples": list(ROLES)[:8]}

    mine = lower_set(user_skills)
    have = [s for s in required if s.lower() in mine]
    missing = [s for s in required if s.lower() not in mine]

    # Required skills are ordered by importance, so the first 2 missing = learn first
    learn_next = [{"skill": s, "links": learning_links(s)} for s in missing[:2]]
    # Develop further = the most important skill the user ALREADY has
    develop = None
    if have:
        develop = {"skill": have[0], "links": learning_links(have[0])}

    qualified = len(missing) == 0
    if qualified:
        message = f"Great news! You already have every skill needed for {role}."
    else:
        message = (f"You don't meet all requirements for {role} yet. "
                   f"You are missing {len(missing)} of {len(required)} skills.")

    jobs = []
    for j in all_jobs:
        if role.lower() in j["title"].lower() or j["title"].lower() in role.lower():
            jobs.append({**j, **match_job(user_skills, split_skills(j["skills"]))})

    return {
        "found": True,
        "title": title,
        "role": role,
        "required": required,
        "have": have,
        "missing": missing,
        "match": round(100 * len(have) / len(required)) if required else 0,
        "qualified": qualified,
        "message": message,
        "learn_next": learn_next,
        "develop": develop,
        "jobs": jobs[:4],
    }
