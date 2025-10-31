# MarketShade-Shop

**Repository**: [https://github.com/JDILEMMAX/MarketShade-Shop.git](https://github.com/JDILEMMAX/MarketShade-Shop.git)

This README is tailored for local development using the included `db.sqlite3`. The Django application code lives in the `app/` directory and templates are in `templates/` and may also be inside `app/`. `manage.py` is at the project root.

---

## Quick folder snapshot (based on your local copy)

```
marketshade_shop/
├─ .vscode/
├─ app/                 # Django app(s) + templates
├─ configs/             # project-level settings/configs
├─ frontend/            # (empty / optional — no external frontend)
├─ static/
├─ templates/
├─ db.sqlite3           # development DB (checked in)
├─ manage.py
├─ custom_settings.py
└─ README.md (this file)
```

---

## Prerequisites

* Python 3.12 or newer
* Git
* `virtualenv` or the built-in `venv` module
* (Optional) PostgreSQL for production or if you want to move off SQLite

---

## 1. Clone (if you haven't already)

```bash
git clone https://github.com/JDILEMMAX/MarketShade-Shop.git
cd MarketShade-Shop
```

If you already have the project locally, work from that folder (for example `C:/Users/KAMIKAZE/Desktop/marketshade_shop`).

---

## 2. Create and activate a virtual environment

**Windows (cmd.exe)**

```cmd
python -m venv marketshade_shop-env
marketshade_shop-env/Scripts/activate
```

**Windows (PowerShell)**

```powershell
python -m venv marketshade_shop-env
marketshade_shop-env/Scripts/Activate.ps1
```

**Unix / macOS / WSL**

```bash
python3 -m venv marketshade_shop-env
source marketshade_shop-env/bin/activate
```

You mentioned your virtual environment is external to the repo. That is fine. Creating it inside the project (as above) is optional.

---

## 3. Generate requirements.txt (commands)

**If your virtual environment is activated (recommended):**

```bash
# Capture exact packages from the active environment
python -m pip freeze > requirements.txt
```

**If you do NOT want to activate the venv and know the exact pip binary path:**

```bash
# Windows example: point directly at the venv pip
marketshade_shop-env/Scripts/pip.exe freeze > requirements.txt

# Unix example:
marketshade_shop-env/bin/pip freeze > requirements.txt
```

**Alternative (generate minimal list from imports)**

```bash
python -m pip install pipreqs
pipreqs . --force
```

**Notes about the command**

* `python -m pip freeze` runs the `pip` module under the same Python interpreter you invoked. The `-m` flag tells Python to run a module as a script. This ensures you use the `pip` that belongs to your current Python/virtual environment rather than a different `pip` on the system.
* `freeze` prints installed packages and their pinned versions in a format `pip` understands.
* The `>` operator redirects output into `requirements.txt` so you can reproduce the environment later.
* `pipreqs` inspects your source files and writes a smaller `requirements.txt` with only the packages your code imports. It can miss packages imported dynamically or used only in optional code paths.

---

## 4. Install dependencies (on a fresh machine / CI)

```bash
# after cloning and activating venv
python -m pip install -U pip setuptools
python -m pip install -r requirements.txt
```

**About the `-r` flag**

* The `-r` (or `--requirement`) flag tells pip to read package specifications from the specified `requirements.txt` file and install all listed dependencies at once, making it the standard, reliable, and reproducible way to set up a project’s environment.
* The file should be one package specification per line (for example `Django==4.2.3` or `requests>=2.31`) and can include comments beginning with `#`.
* Using `python -m pip install -r requirements.txt` ensures that packages are installed into the correct Python environment because `python -m pip` runs the pip module using the exact Python interpreter you invoked. This guarantees that installations go into that interpreter’s `site-packages`, such as your active virtual environment.
* In contrast, running `pip` alone relies on the system `PATH`, which may point to a different installation of pip and accidentally install packages into the wrong environment.
* When your virtual environment is active, both commands usually work the same, but `python -m pip` is explicit and safer. The simpler form below often works if the venv is active, but it’s less explicit:

```bash
pip install -r requirements.txt
```

---

## 5. Database & migrations (SQLite default)

```bash
python manage.py makemigrations
python manage.py migrate
```

**Create superuser**

```bash
python manage.py createsuperuser
# follow prompts for username/email/password
```

You can create an admin user with the email/username you prefer (for example `admin@marketshade.co.ke`).

**Run development server**

```bash
python manage.py runserver 127.0.0.1:8000
# Admin site: http://127.0.0.1:8000/admin
```

---

## 6. Optional: PostgreSQL setup (production or if you prefer)

1. Install PostgreSQL and create a database and user.
2. Update your Django settings (search for `DATABASES` in `configs/`, `custom_settings.py`, or your project settings) with the `postgresql` engine and credentials. Example:

```py
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "your_database_name",
        "USER": "your_db_user",
        "PASSWORD": "your_db_password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```

3. Install the driver and run migrations:

```bash
python -m pip install psycopg2-binary --only-binary :all:
python manage.py migrate
```

---

## 7. Important project hygiene & tips

Example `.gitignore` content:

```
marketshade_shop-env/
*.pyc
__pycache__/
db.sqlite3
.env
.env.*
```

If `db.sqlite3` is currently checked in and you want to remove it:

```bash
git rm --cached db.sqlite3
echo "db.sqlite3" >> .gitignore
git add .gitignore
git commit -m "Remove local sqlite DB and ignore it"
```

Keep secrets (for example `SECRET_KEY` and DB passwords) out of source control. Use environment variables or a `.env` file loaded by `python-decouple` or `django-environ`.

If `custom_settings.py` exists and is used by your project, inspect it for overrides of `DATABASES`, `SECRET_KEY`, or other environment-specific settings.

---

## 8. Troubleshooting

* If `pip install -r requirements.txt` fails on a package that needs compilation, install system-level build tools (Visual C++ Build Tools on Windows or `build-essential` on Debian/Ubuntu).
* If you get `ModuleNotFoundError` when running Django management commands, confirm the virtual environment is active and that the `python` you are calling is the intended interpreter.

---

## 9. Next steps & suggestions

* For deployment: remove `db.sqlite3` from the repo and use PostgreSQL (or another production-ready DB).
* Pin package versions in `requirements.txt` (generated by `pip freeze`) for reproducible deployments.
* Add documentation for deployment and CI, and keep sensitive configuration out of source control.

---

Generated on: Oct 31, 2025
