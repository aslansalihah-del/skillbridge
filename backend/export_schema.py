"""Writes schema.sql (PostgreSQL tables + sample jobs) for the project report / Supabase.
Run: python export_schema.py"""
import db
from seed_data import JOBS


def sql_text(v):
    return "'" + str(v).replace("'", "''") + "'"


lines = ["-- SkillBridge database schema (PostgreSQL / Supabase)",
         "-- Note: the backend also creates these tables automatically the first time it starts.", ""]
for statement in db.schema_sql(postgres=True).split(";"):
    if statement.strip():
        lines.append(statement.strip() + ";\n")

lines.append("-- Sample jobs")
for j in JOBS:
    values = [j["title"], j["company"], j["location"], j["job_type"], j["salary"],
              ", ".join(j["skills"]), j["description"], "2026-12-06T00:00:00"]
    lines.append("INSERT INTO jobs (title, company, location, job_type, salary, skills, description, created_at) "
                 "VALUES (" + ", ".join(sql_text(v) for v in values) + ");")

with open("schema.sql", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print("schema.sql written")
