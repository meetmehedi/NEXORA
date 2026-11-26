release: python manage.py migrate --noinput && python manage.py setup_roles
web: gunicorn config.wsgi:application -c gunicorn.conf.py
