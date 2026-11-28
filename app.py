import datetime
import json
import re
from pathlib import Path

import ollama
from flask import Flask, jsonify, render_template, request

from google_calendar import events_on, add_event, delete_event
from gmail_reader import recent_emails
from google_forms import read_form

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
MODEL = "qwen2.5:3b"

app = Flask(__name__)


def load_profile():
    path = DATA / "profile.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def ask(prompt):
    reply = ollama.chat(model=MODEL, messages=[{"role": "user", "content": prompt}], format="json")
    text = re.sub(r"```(json)?", "", reply["message"]["content"]).strip()
    return json.loads(text)


def to_min(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def to_hhmm(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def busy_list(evs):
    out = []
    for e in evs:
        s = to_min(e["start"])
        en = to_min(e["end"])
        if en <= s:
            en = 1440
        out.append((s, en))
    return sorted(out)


def free_windows(evs, min_len=15):
    cursor, out = 0, []
    for s, e in busy_list(evs):
        if s > cursor:
            out.append((cursor, s))
        cursor = max(cursor, e)
    if cursor < 1440:
        out.append((cursor, 1440))
    return [(a, b) for a, b in out if b - a >= min_len]


def slot_starts(evs, duration, preferred=None, limit=4):
    starts = []
    for a, b in free_windows(evs, min_len=duration):
        starts.extend(range(a, b - duration + 1, 15))
    if preferred is not None:
        starts.sort(key=lambda t: abs(t - preferred))
    return [to_hhmm(t) for t in starts[:limit]]


def day_or_today(value):
    return value or datetime.date.today().isoformat()


@app.errorhandler(Exception)
def on_error(e):
    return jsonify(error=str(e)), 500


@app.route("/")
def home():
    return render_template("index.html")


# ---------- calendar (Google) ----------

@app.get("/api/events")
def events():
    return jsonify(events=events_on(day_or_today(request.args.get("date"))))


@app.get("/api/day")
def day():
    d = day_or_today(request.args.get("date"))
    evs = events_on(d)
    free = [{"start": to_hhmm(a), "end": to_hhmm(b)} for a, b in free_windows(evs)]
    return jsonify(events=evs, free=free)


@app.post("/api/calendar/add-text")
def calendar_add_text():
    text = request.json["text"]
    today = datetime.date.today().isoformat()
    p = ask(f"""
Today's date is {today}. Read the request and return only JSON with these keys:
"title" (short, for example "Call with Ravi"),
"duration_minutes" (number, default 30),
"date" (YYYY-MM-DD; resolve words like tomorrow from today's date; default {today}),
"start_time" (24-hour HH:MM, or empty string if no time was given).

Request: {text}
""")
    date = str(p.get("date") or today)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        date = today
    m = re.search(r"\d+", str(p.get("duration_minutes") or ""))
    duration = int(m.group()) if m else 30
    title = p.get("title") or "Event"
    raw_start = str(p.get("start_time") or "")
    preferred = to_min(raw_start) if re.fullmatch(r"\d{1,2}:\d{2}", raw_start) else None

    evs = events_on(date)
    options = slot_starts(evs, duration, preferred)
    if preferred is not None and options and options[0] == to_hhmm(preferred):
        start = to_hhmm(preferred)
        end = to_hhmm(preferred + duration)
        add_event(title, date, start, end)
        return jsonify(status="added", title=title, date=date, start=start, end=end)

    if preferred is not None:
        message = f"{to_hhmm(preferred)} is busy. Pick a free time below."
    else:
        message = "Pick a free time below."
    return jsonify(status="choose", title=title, date=date, duration=duration,
                   slots=options, message=message)


@app.post("/api/calendar/add")
def calendar_add():
    b = request.json
    start = to_min(b["start"])
    end = to_min(b["end"]) if b.get("end") else start + int(b["duration"])
    if end <= start:
        raise ValueError("End time must be after start time.")
    if end > 1440:
        raise ValueError("Events must end before midnight.")
    for s, e in busy_list(events_on(b["date"])):
        if start < e and end > s:
            raise ValueError("That time clashes with an existing event. Nothing was added.")
    add_event(b["title"], b["date"], b["start"], to_hhmm(end))
    return jsonify(ok=True)


@app.post("/api/calendar/delete")
def calendar_delete():
    delete_event(request.json["id"])
    return jsonify(ok=True)


# ---------- basic details ----------

@app.get("/api/profile")
def profile_get():
    return jsonify(load_profile())


@app.post("/api/profile")
def profile_save():
    DATA.mkdir(exist_ok=True)
    (DATA / "profile.json").write_text(
        json.dumps(request.json, indent=2, ensure_ascii=False), encoding="utf-8")
    return jsonify(ok=True)


# ---------- inbox (Gmail) ----------

@app.get("/api/inbox/gmail")
def inbox_gmail():
    out = []
    for m in recent_emails(count=5):
        a = ask(f"""
Read this email. Return only JSON with fields:
"summary" (one short sentence), "urgent" (true or false), "action" (one short phrase).

From: {m['from']}
Subject: {m['subject']}
Snippet: {m['snippet']}
""")
        out.append({**m,
                    "summary": a.get("summary", ""),
                    "urgent": str(a.get("urgent")).lower() == "true",
                    "action": a.get("action", "")})
    return jsonify(emails=out)


# ---------- google forms ----------

@app.post("/api/forms/fill")
def forms_fill():
    link = request.json["link"].strip()
    form = read_form(link)
    if not form["questions"]:
        raise ValueError("No fillable questions were found in this form.")

    profile = load_profile()
    if not any(str(v).strip() for v in profile.values()):
        raise ValueError("Save your basic details first, in the Forms section.")

    lines = []
    for i, q in enumerate(form["questions"]):
        text = f"{i}: {q['label']}"
        if q["options"]:
            text += f" (choose one of: {' | '.join(q['options'])})"
        lines.append(text)

    answers = ask(f"""
Answer each numbered form question using only the person's details.
If the details do not contain the answer, use an empty string.
For questions that list choices, answer with one of those choices exactly.
Return only JSON like {{"0": "answer", "1": "answer"}}

QUESTIONS:
{chr(10).join(lines)}

DETAILS:
{json.dumps(profile, ensure_ascii=False)}
""")
    if not isinstance(answers, dict):
        answers = {}
    for i, q in enumerate(form["questions"]):
        q["value"] = str(answers.get(str(i), "") or "")
    return jsonify(form_id=form["form_id"], title=form["title"], questions=form["questions"])


if __name__ == "__main__":
    print("AVAIL is running. Open http://127.0.0.1:5000")
    app.run(port=5000, debug=False)