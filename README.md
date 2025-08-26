# Student Performance Tracker (Flask)

A simple Flask web application for tracking students and their subject-wise grades, computing averages, and generating basic reports (class average and subject topper).

## Features
- Add students (unique roll numbers)
- Add, edit, delete grades per subject
- View student details with average grade
- Reports page for subject-wise class average and topper
- SQLite by default; compatible with Postgres via `DATABASE_URL`
- Ready for deployment on Render/Heroku/other PaaS (Procfile + gunicorn)

## Project Structure
```
student_tracker/
├── app.py
├── requirements.txt
├── Procfile
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_student.html
│   ├── student_detail.html
│   ├── add_grade.html
│   ├── edit_grade.html
│   └── reports.html
└── static/
```
## Local Setup
1. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the app**
   ```bash
   export FLASK_APP=app.py  # Windows: set FLASK_APP=app.py
   python app.py
   ```
   Visit http://127.0.0.1:5000

## Deployment (Heroku-style)
1. Commit the repo and create an app on Heroku (or Render/etc.).
2. Set environment variables as needed:
   - `SECRET_KEY` (optional)
   - `DATABASE_URL` (if using Postgres; e.g., provided by the platform)
3. Push your code. The `Procfile` runs: `web: gunicorn app:app`

## Notes
- Scores are validated to be between 0 and 100.
- Averages are rounded to 2 decimal places.
- Database tables are created automatically on first run.
