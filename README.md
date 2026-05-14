# LABKIT

LABKIT is a combined Django workspace for multiple lab engineering tools.

## What this repo contains

- `home/` - branded landing page and app chooser
- `packing_app/` - particle packing workflows
- `mixtures/` - simplex mixture design workflows
- `cc_play/` - CC strength prediction studio (Django port from Streamlit)
- `doe_studio/` - DOE Studio for factorial/Taguchi/RSM design and response modeling
- `labkit_project/` - Django project settings and routing

## Local run

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Run `python manage.py migrate`.
4. Run `python manage.py runserver`.

## GitHub upload by web

1. Create a GitHub repository under your account as `labkit`.
2. In GitHub, open the new repo and click Add file -> Upload files.
3. Upload the contents of this `LABKIT/` folder.
4. Commit the upload to the default branch.
5. Keep this structure unchanged so Django imports and templates resolve correctly.

## PythonAnywhere deploy (free tier, Python 3.9)

1. Delete/disable your previous Web app first so your domain can be reused:
   - Web tab -> open old app -> Delete.
2. Create a new Web app:
   - Web tab -> Add a new web app -> choose `sorathep.pythonanywhere.com`.
   - Choose Manual configuration -> Python 3.9.
3. In a Bash console, clone your new repo:
   - `cd ~`
   - `git clone https://github.com/Earb-s/labkit.git`
   - `cd labkit`
4. Create and activate virtualenv:
   - `mkvirtualenv --python=/usr/bin/python3.9 labkit-39`
   - `workon labkit-39`
5. Install minimal requirements (free-tier friendly):
   - `pip install -r requirements-pythonanywhere.txt`
   - If one package fails due storage or wheel limits, skip it and continue; install only missing import packages when runtime errors show them.
6. Set environment variables in Web tab (or WSGI file):
   - `DJANGO_SECRET_KEY`
   - `DJANGO_DEBUG=False`
   - `DJANGO_ALLOWED_HOSTS=sorathep.pythonanywhere.com`
   - `DJANGO_CSRF_TRUSTED_ORIGINS=https://sorathep.pythonanywhere.com`
7. Run Django deploy steps:
   - `python manage.py migrate`
   - `python manage.py collectstatic --noinput`
8. In Web tab -> Static files mapping:
   - URL: `/static/`
   - Directory: `/home/sorathep/labkit/staticfiles`
9. Configure WSGI file to point at this project and virtualenv, then Reload web app.

If `mkvirtualenv` says Python 3.9 is unavailable, choose the closest available version on your account, then keep the same steps.

## Upgrade app without breaking PythonAnywhere linkage

This keeps the same folder/linkage and replaces files in place.

1. On your computer, update project files in the same `labkit` structure.
2. Open GitHub repository `Earb-s/labkit` in browser.
3. Use Add file -> Upload files, then drag updated files/folders and commit.
4. In PythonAnywhere console:
   - `workon labkit-39`
   - `cd ~/labkit`
   - If using Git clone linkage: `git pull`
   - If using manual upload linkage: replace files in Files tab with same names/paths
5. Run only required update commands:
   - `pip install -r requirements-pythonanywhere.txt` (only if dependencies changed)
   - `python manage.py migrate` (only if models changed)
   - `python manage.py collectstatic --noinput` (if static/templates changed)
6. Reload web app from PythonAnywhere Web tab.

Tip for free-tier storage: keep only `requirements-pythonanywhere.txt` minimal, avoid installing heavy packages unless import errors show they are missing.
