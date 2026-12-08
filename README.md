# SkillMatch

**A practical career toolkit for students and professionals.**

SkillMatch helps users upload or paste a resume, compare it with a job description, understand matched and missing skills, and receive a clear next-step plan.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-3.1-black)
![License](https://img.shields.io/badge/License-MIT-green)

## Features

- Resume upload: PDF, DOCX, and TXT
- ATS-style resume score and job-match report
- Extracted skill and keyword matching
- Resume credibility and action-word checks
- Vague phrase and measurable achievement detection
- Matched and missing skill lists
- Personalized 7-day skill-gap sprint
- Career guidance chat
- Email/password registration and login
- Optional Google OAuth sign-in
- SQLite account storage
- Responsive desktop and mobile interface

## Screenshots

Add screenshots here after uploading the project:

```text
screenshots/homepage.png
screenshots/resume-report.png
screenshots/sign-in.png
```

## Tech Stack

- Python 3.13
- Flask
- SQLite
- PyPDF2
- python-docx
- Authlib
- HTML, CSS, and JavaScript
- Gunicorn
- Docker

## Quick Start on Windows

```powershell
.\setup.ps1
.\run.ps1
```

Open:

```text
http://127.0.0.1:5000
```

## Manual Setup

### Windows

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Run with Docker

```bash
docker build -t skillmatch .
docker run -p 8080:8080 skillmatch
```

Open:

```text
http://localhost:8080
```

## Google Sign-In

Google sign-in is optional.

1. Create OAuth 2.0 Web credentials in Google Cloud Console.
2. Add this redirect URI:

```text
http://127.0.0.1:5000/auth/google/callback
```

3. Set environment variables:

```text
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret
SECRET_KEY=your_random_secret
```

When deployed, replace the local redirect URI with:

```text
https://your-domain/auth/google/callback
```

Password registration and login continue to work without Google OAuth.

## Deploy

### Render

- Create a Web Service
- Connect this GitHub repository
- Build command:

```text
pip install -r requirements.txt
```

- Start command:

```text
gunicorn --bind 0.0.0.0:$PORT app:app
```

The repository also includes `render.yaml`.

### Railway or Heroku-compatible hosting

Use:

```text
gunicorn --bind 0.0.0.0:$PORT app:app
```

The included `Procfile` is supported.

### Docker hosting

Deploy using the included `Dockerfile`.

## Privacy

- Resume text is processed for the analysis request.
- Resume text is not saved in the SQLite database.
- Account credentials use password hashes.
- Google sign-in is optional.
- Replace the local secret key before public deployment.

## Project Structure

```text
SkillMatch_AI/
├── app.py
├── templates/
│   ├── ats.html
│   ├── career.html
│   └── index.html
├── test_app.py
├── requirements.txt
├── Dockerfile
├── Procfile
├── render.yaml
├── setup.ps1
├── run.ps1
└── README.md
```

## Testing

```bash
python -m pytest -q
```

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Open a pull request.

## License

Add a license file before publishing as an open-source project. MIT is recommended for a general-purpose student project.
