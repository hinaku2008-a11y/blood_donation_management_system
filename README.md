# Advanced Blood Donation Management System

A Flask-based role-aware blood donation coordination application for a Software Engineering Lab project.

## Features
- Donor, recipient and administrator accounts
- Secure password hashing and login sessions
- Role-based dashboards and protected routes
- Donor and recipient profiles; city/blood-group donor search
- Blood request creation and status tracking
- Admin user/request management
- In-app notifications
- Donation history
- Dashboard statistics
- SQLite locally; PostgreSQL through `DATABASE_URL`

> This application coordinates requests and donor discovery. It does not determine medical eligibility, blood compatibility, or authorize transfusions. Those decisions belong to qualified medical professionals and authorized blood banks.

## Windows / VS Code setup

1. Install Python 3.11 or newer.
2. Extract the ZIP and open this folder in VS Code.
3. Open Terminal in this folder and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python run.py
```

4. Visit http://127.0.0.1:5000

The SQLite database is created automatically in `instance/blood_donation.db`.

## First admin account
Register a normal account, then promote it using the Flask shell:

```powershell
flask --app run.py shell
```

```python
from app.extensions import db
from app.models import User
u = User.query.filter_by(email="your-email@example.com").first()
u.role = "admin"
db.session.commit()
```

Log out and back in to access the admin dashboard. Do not expose admin promotion in a public deployment.

## Online deployment (Render-compatible)
- Create a PostgreSQL database and a Python web service.
- Set `DATABASE_URL` to the provider's PostgreSQL connection string.
- Set `SECRET_KEY` to a long random secret.
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn run:app`
- Set `FLASK_DEBUG=0`.

The app creates its tables at startup. For a production system, add Alembic/Flask-Migrate migrations before evolving the schema.

## Tests

```powershell
pytest -q
```

## Project structure

```text
app/
  __init__.py
  extensions.py
  models.py
  auth/routes.py
  main/routes.py
  donor/routes.py
  recipient/routes.py
  admin/routes.py
  templates/
  static/css/style.css
  static/js/app.js
tests/
```
