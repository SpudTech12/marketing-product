# Marketing Automation System

## Setup

1. Create virtualenv and install deps:
```
pip install -r requirements.txt
```

2. Configure PostgreSQL (DB name marketing_db, user postgres, password postgres) or edit settings.py.

3. Run migrations:
```
python manage.py makemigrations
python manage.py migrate
```

4. Create superuser:
```
python manage.py createsuperuser
```

5. Run server:
```
python manage.py runserver
```

Visit http://127.0.0.1:8000/
Admin: http://127.0.0.1:8000/admin/
