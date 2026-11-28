# Hospital Management System

A web application built with Flask for managing departments, doctors, patients and appointments, with separate access for admins, doctors and patients.

## Features

**Admin**
- Dashboard with counts of doctors, patients and appointments
- Add departments; add, edit and delete doctors
- View and delete patients
- View and cancel appointments
- Search doctors and patients by name

**Doctor**
- View upcoming appointments
- Set available days for the next 7 days
- Complete appointments with diagnosis, prescription and notes
- Cancel appointments and view patient history

**Patient**
- Register and sign in
- View departments and doctors
- Book and cancel appointments
- View upcoming and past appointments

## Tech Stack

- Python, Flask
- SQLite with Flask-SQLAlchemy and Flask-Migrate
- Flask-Login and Flask-WTF
- Jinja2 templates and CSS

## Project Structure

```
app/            Application code, templates and static files
migrations/     Database migrations
scripts/        Image optimisation script
config.py       Configuration
db_create.py    Creates the database and the admin account
run.py          Application entry point
```

## Setup

Python 3.11 is recommended.

1. Clone the repository:

```
git clone https://github.com/23f2005076-creator/Hospital-Management-system.git
cd Hospital-Management-system
```

2. Create and activate a virtual environment.

Windows:

```
py -3.11 -m venv .venv
.venv\Scripts\activate
```

Linux / macOS:

```
python3.11 -m venv .venv
source .venv/bin/activate
```

3. Install the dependencies:

```
pip install -r requirements.txt
```

4. Create the database (first run only):

```
python db_create.py
```

Then mark the migrations as applied. Windows PowerShell:

```
$env:FLASK_APP = "run.py"
flask db stamp head
```

Linux / macOS:

```
FLASK_APP=run.py flask db stamp head
```

5. Start the application:

```
python run.py
```

Open http://127.0.0.1:5000 in your browser.

## Configuration

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Secret key for sessions and forms. Set your own value. |
| `DATABASE_URL` | Optional database address. Defaults to the local `app.db` file. |

The initial admin account is defined in `db_create.py`. Change its password there before creating the database.

`run.py` starts Flask in debug mode, which is for local development only.
