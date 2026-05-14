# LABKIT Deployment Guide (GitHub -> PythonAnywhere Free Tier)

This guide is written for:
- GitHub account: `Earb-s`
- New repo name: `labkit`
- PythonAnywhere domain: `sorathep.pythonanywhere.com`

## A) Prepare and upload to GitHub

1. Make sure the project folder is clean:
   - Do not upload runtime-generated files (`db.sqlite3`, `staticfiles/`, local env folders).
   - `.gitignore` in this repo already excludes these.
2. In GitHub, create repository:
   - Name: `labkit`
   - Visibility: your choice (private/public)
   - Do not add extra README/license from GitHub UI if you are uploading files directly.
3. Upload files manually:
   - Open repo -> Add file -> Upload files.
   - Drag-drop the contents of your local `LABKIT/` folder.
   - Commit.

## B) Remove previous PythonAnywhere app

You said you already have a previous app. Free tier allows limited web apps, so remove old one first:

1. Open PythonAnywhere -> Web tab.
2. Open the old web app.
3. Click Delete (or disable if you want temporary backup, but delete is cleaner for free tier).
4. Confirm deletion.

## C) Create new PythonAnywhere web app

1. Web tab -> Add a new web app.
2. Select domain: `sorathep.pythonanywhere.com`.
3. Choose Manual configuration.
4. Choose Python 3.9.

## D) Clone repo and set virtualenv

In PythonAnywhere Bash console:

```bash
cd ~
git clone https://github.com/Earb-s/labkit.git
cd labkit
mkvirtualenv --python=/usr/bin/python3.9 labkit-39
workon labkit-39
pip install -r requirements-pythonanywhere.txt
```

If install fails due free-tier limits:
- Keep `Django` as required.
- Install extra packages only when import errors appear in error log.
- Avoid heavy unused packages.

## E) Django setup commands

Still in Bash:

```bash
cd ~/labkit
workon labkit-39
python manage.py migrate
python manage.py collectstatic --noinput
```

## F) Configure Web app paths

In Web tab settings:

1. Source code:
   - `/home/sorathep/labkit`
2. Working directory:
   - `/home/sorathep/labkit`
3. Virtualenv:
   - `/home/sorathep/.virtualenvs/labkit-39`
4. Static files mapping:
   - URL: `/static/`
   - Directory: `/home/sorathep/labkit/staticfiles`

## G) WSGI file setup

In Web tab, open WSGI configuration file and ensure core lines are like:

```python
import os
import sys

path = '/home/sorathep/labkit'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'labkit_project.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

## H) Environment variables (recommended)

In Web tab -> Environment variables:

- `DJANGO_SECRET_KEY`: strong secret
- `DJANGO_DEBUG`: `False`
- `DJANGO_ALLOWED_HOSTS`: `sorathep.pythonanywhere.com`
- `DJANGO_CSRF_TRUSTED_ORIGINS`: `https://sorathep.pythonanywhere.com`

## I) Reload and verify

1. Click Reload in Web tab.
2. Open `https://sorathep.pythonanywhere.com`.
3. If error appears:
   - Check Error log in Web tab.
   - Install only the missing package shown by ImportError.
   - Reload.

## J) Future updates

After pushing updates to GitHub:

```bash
cd ~/labkit
workon labkit-39
git pull
python manage.py migrate
python manage.py collectstatic --noinput
```

Then click Reload in Web tab.
