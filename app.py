from io import BytesIO
import os
import re
import sqlite3

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from authlib.integrations.flask_client import OAuth
from PyPDF2 import PdfReader
from docx import Document

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "skillmatch-local-development-key")
DATABASE = os.path.join(os.path.dirname(__file__), "skillmatch.db")


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)")


init_db()


SKILLS = {
    "Python": ["python"], "Java": ["java"], "C++": ["c++", "cpp"],
    "JavaScript": ["javascript", "js"], "HTML": ["html"], "CSS": ["css"],
    "SQL": ["sql", "mysql", "postgresql"], "Machine Learning": ["machine learning", "ml"],
    "Data Structures": ["data structures", "dsa", "algorithms"],
    "React": ["react", "reactjs"], "Flask": ["flask"], "Django": ["django"],
    "Communication": ["communication"], "Leadership": ["leadership"],
    "Problem Solving": ["problem solving", "problem-solving"]
}

WEIGHTS = {
    "Python": 3, "Java": 3, "C++": 3, "JavaScript": 2, "HTML": 1,
    "CSS": 1, "SQL": 3, "Machine Learning": 3, "Data Structures": 3,
    "React": 2, "Flask": 2, "Django": 2, "Communication": 1,
    "Leadership": 1, "Problem Solving": 2
}

ACTION_WORDS = ["developed", "created", "designed", "built", "implemented", "managed", "improved", "analyzed", "led", "automated", "achieved", "optimized", "launched"]
VAGUE_PHRASES = ["hardworking", "good communication skills", "team player", "quick learner", "responsible for", "worked on", "self motivated"]

PROJECT_IDEAS = {
    "Python": "Build a Python automation tool that solves a real student problem.",
    "Java": "Create a Java console application with tests and a clean README.",
    "C++": "Build a C++ algorithm visualizer and publish a benchmark comparison.",
    "JavaScript": "Build an interactive JavaScript app and document its features.",
    "HTML": "Create an accessible responsive web page from a public design brief.",
    "CSS": "Recreate a polished responsive interface and add dark mode.",
    "SQL": "Design a database, load sample data, and publish five useful reports.",
    "Machine Learning": "Train a beginner ML model and explain its metrics in a notebook.",
    "Data Structures": "Solve and document 10 algorithm problems with complexity analysis.",
    "React": "Create a React dashboard using reusable components and local state.",
    "Flask": "Build a Flask CRUD app with validation and automated tests.",
    "Django": "Develop a Django app with authentication and an admin dashboard.",
    "Communication": "Present a 3-minute project demo and capture audience feedback.",
    "Leadership": "Lead a small team project; assign tasks and publish a sprint retrospective.",
    "Problem Solving": "Document how you diagnosed and solved a difficult technical bug."
}


def find_skills(text):
    found = []
    for skill, aliases in SKILLS.items():
        for alias in aliases:
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
            if re.search(pattern, text, re.IGNORECASE):
                found.append(skill)
                break
    return found


def credibility_check(resume):
    lower = resume.lower()
    numbers = re.findall(r"\b\d+(?:\.\d+)?%?\b", resume)
    actions = [word for word in ACTION_WORDS if re.search(r"\b" + re.escape(word) + r"\b", lower)]
    vague = [phrase for phrase in VAGUE_PHRASES if phrase in lower]

    score = min(len(set(numbers)) * 10, 30) + min(len(set(actions)) * 8, 40)
    score += 30 if not vague else max(0, 30 - len(vague) * 10)
    suggestions = []
    if not numbers:
        suggestions.append("Add measurable outcomes, such as percentages, users reached, time saved, or revenue impact.")
    if not actions:
        suggestions.append("Begin bullets with strong verbs such as built, improved, automated, or launched.")
    if vague:
        suggestions.append("Replace vague phrases with specific evidence: " + ", ".join(vague) + ".")
    if not suggestions:
        suggestions.append("Strong draft: your resume includes measurable outcomes and clear action words.")
    return min(score, 100), suggestions, actions, numbers, vague


def extract_pdf(file_storage):
    try:
        reader = PdfReader(BytesIO(file_storage.read()))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""


def extract_docx(file_storage):
    try:
        document = Document(file_storage)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    except Exception:
        return ""


def make_skill_sprint(missing):
    if not missing:
        return {
            "title": "Portfolio Proof Sprint",
            "summary": "Your resume already covers the detected job skills. Create a cross-functional project to prove impact.",
            "days": ["Plan one portfolio-ready project", "Build the core feature", "Add tests and accessibility", "Deploy and document the project", "Write a measurable case study", "Share your demo", "Update your resume and LinkedIn"]
        }

    lead_skill = missing[0]
    return {
        "title": f"7-Day {lead_skill} Skill Gap Sprint",
        "summary": PROJECT_IDEAS.get(lead_skill, f"Build a small portfolio project demonstrating {lead_skill}."),
        "days": [
            f"Day 1: Learn {lead_skill} fundamentals through one small tutorial",
            f"Day 2: Define a real problem and project scope",
            f"Day 3: Implement the minimum useful feature using {lead_skill}",
            "Day 4: Add tests and improve edge-case handling",
            "Day 5: Make the result responsive and accessible",
            "Day 6: Deploy, write a README, and record a short demo",
            f"Day 7: Add measurable results and {lead_skill} evidence to your resume"
        ]
    }


CHAT_GUIDANCE = {
    "resume": "For your resume, start with a clear summary, then put your strongest projects and experience near the top. For each point, mention what you did, how you did it, and the result. For example: ‘Built a Flask app used by 20 students, improving signup time by 30%.’ If you paste a bullet here, I can help rewrite it naturally.",
    "interview": "A good way to prepare is to choose 5 moments from your projects or internships. For each one, explain the situation, your responsibility, the action you took, and what changed. Keep the answer to about 90 seconds and mention one honest lesson learned.",
    "project": "Pick one problem you genuinely care about and build the smallest useful version. Keep a README, screenshots or a demo, one clear feature list, and 2–3 real results. That will tell a stronger story than a large unfinished project.",
    "skill": "Look through the job description and count repeated skills. Prioritize the top three, learn one concept at a time, and create a small proof of work for each. A working example is more useful for your resume than another certificate alone.",
    "linkedin": "Make your headline specific: role or goal, strongest skill, and a proof point. In the About section, tell a short career story instead of repeating your resume. Then pin 1–2 projects that show what you can actually build.",
}


def chat_reply(message):
    text = message.lower()
    if any(word in text for word in ("resume", "cv", "bullet")):
        return CHAT_GUIDANCE["resume"]
    if any(word in text for word in ("interview", "star", "question")):
        return CHAT_GUIDANCE["interview"]
    if any(word in text for word in ("project", "portfolio", "github")):
        return CHAT_GUIDANCE["project"]
    if any(word in text for word in ("linkedin", "profile", "network")):
        return CHAT_GUIDANCE["linkedin"]
    if any(word in text for word in ("skill", "learn", "missing", "gap")):
        return CHAT_GUIDANCE["skill"]
    return "Sure — tell me what you are working on. I can help with a resume bullet, a project idea, interview preparation, or which skill to learn first."


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    resume = ""
    job = ""

    if request.method == "POST":
        resume = request.form.get("resume", "").strip()
        job = request.form.get("job", "").strip()
        resume_file = request.files.get("resume_file")

        if resume_file and resume_file.filename:
            filename = resume_file.filename.lower()
            if filename.endswith(".pdf"):
                uploaded_text = extract_pdf(resume_file)
            elif filename.endswith(".docx"):
                uploaded_text = extract_docx(resume_file)
            elif filename.endswith(".txt"):
                uploaded_text = resume_file.read().decode("utf-8", errors="ignore")
            else:
                uploaded_text = ""
            if uploaded_text:
                resume = uploaded_text

        resume_skills = find_skills(resume)
        job_skills = find_skills(job)
        matched = [skill for skill in job_skills if skill in resume_skills]
        missing = [skill for skill in job_skills if skill not in resume_skills]

        total_weight = sum(WEIGHTS[skill] for skill in job_skills)
        matched_weight = sum(WEIGHTS[skill] for skill in matched)
        match_score = round(matched_weight / total_weight * 100) if total_weight else 0
        priority = sorted(missing, key=lambda skill: WEIGHTS[skill], reverse=True)
        credibility, suggestions, actions, numbers, vague = credibility_check(resume)

        result = {
            "match": match_score,
            "credibility": credibility,
            "matched": matched,
            "missing": missing,
            "priority": priority,
            "suggestions": suggestions,
            "actions": actions,
            "numbers": numbers,
            "vague": vague,
            "sprint": make_skill_sprint(priority)
        }

    auth_error = session.pop("auth_error", None)
    return render_template(
        "ats.html",
        result=result,
        resume=resume,
        job=job,
        user_name=session.get("user_name"),
        auth_error=auth_error,
    )


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.route("/chat", methods=["POST"])
def chat():
    message = (request.get_json(silent=True) or {}).get("message", "").strip()
    if not message:
        return jsonify({"reply": "Ask about resumes, skill gaps, projects, interviews, or LinkedIn."})
    return jsonify({"reply": chat_reply(message)})


@app.route("/register", methods=["POST"])
def register():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not name or not email or len(password) < 6:
        session["auth_error"] = "Enter your name, email, and a password of at least 6 characters."
        return redirect(url_for("home") + "#auth")

    try:
        with get_db() as connection:
            connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            )
    except sqlite3.IntegrityError:
        session["auth_error"] = "That email is already registered. Please sign in."
        return redirect(url_for("home") + "#auth")

    session["user_name"] = name
    session["user_email"] = email
    session.pop("auth_error", None)
    return redirect(url_for("home"))


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    with get_db() as connection:
        user = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        session["auth_error"] = "Email or password is incorrect."
        return redirect(url_for("home") + "#auth")

    session["user_name"] = user["name"]
    session["user_email"] = user["email"]
    session.pop("auth_error", None)
    return redirect(url_for("home"))


@app.route("/logout")
def logout():
    session.pop("user_name", None)
    session.pop("user_email", None)
    session.pop("auth_error", None)
    return redirect(url_for("home"))


oauth = OAuth(app)
google = oauth.register(
    name="google",
    client_id=os.environ.get("GOOGLE_CLIENT_ID"),
    client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)


@app.route("/auth/google")
def google_login():
    if not os.environ.get("GOOGLE_CLIENT_ID"):
        session["auth_error"] = "Google sign-in is not configured yet. Add GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET."
        return redirect(url_for("home") + "#auth")
    return google.authorize_redirect(url_for("google_callback", _external=True))


@app.route("/auth/google/callback")
def google_callback():
    try:
        token = google.authorize_access_token()
        user_info = google.userinfo()
    except Exception:
        session["auth_error"] = "Google sign-in could not be completed. Please try again."
        return redirect(url_for("home") + "#auth")

    email = (user_info.get("email") or "").strip().lower()
    name = user_info.get("name") or email.split("@")[0]
    if not email:
        session["auth_error"] = "Google did not provide an email address."
        return redirect(url_for("home") + "#auth")

    with get_db() as connection:
        user = connection.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user:
            connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(os.urandom(24).hex())),
            )

    session["user_name"] = name
    session["user_email"] = email
    session.pop("auth_error", None)
    return redirect(url_for("home"))


@app.route("/interview", methods=["POST"])
def interview():
    payload = request.get_json(silent=True) or {}
    resume = payload.get("resume", "")
    job = payload.get("job", "")
    resume_skills = find_skills(resume)
    job_skills = find_skills(job)
    missing = [skill for skill in job_skills if skill not in resume_skills]

    questions = [
        "Tell me about a project that demonstrates how you approach difficult problems.",
        "Which skill in this role are you strongest in, and how have you proved it?",
    ]
    for skill in (missing or job_skills or resume_skills)[:4]:
        questions.append(f"How would you explain {skill} to someone with no technical background?")
        questions.append(f"Give an example of when you used {skill}, or describe a small project you could build to gain evidence.")

    return jsonify({"questions": list(dict.fromkeys(questions))[:8]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
