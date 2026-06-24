# TaskFlow — Django To-Do App

A real, working task management app with user accounts, categories, priorities,
filtering, search, and pagination — styled with Tailwind CSS.

## Features (Part 1)
- User signup / login / logout (each user only sees their own tasks)
- Create, edit, delete, and toggle-complete tasks
- Categories with color tags
- Priority levels (Low / Medium / High)
- Filter by status, priority, category + free-text search
- Sort by due date, priority, creation date, or title
- Dashboard stats (total / pending / completed / overdue)
- Pagination (50 tasks per page)
- Clean, responsive Tailwind UI
- Django admin panel for managing data directly

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create an admin account (optional, for /admin/)
python manage.py createsuperuser

# 5. Run the dev server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** — sign up, log in, and start adding tasks.
Visit **http://127.0.0.1:8000/admin/** to manage data directly (use the superuser login).

## Project structure

```
todo_project/
├── accounts/          # signup / login / logout
├── tasks/             # models, views, forms, urls for tasks + categories
├── templates/
│   ├── base.html
│   ├── accounts/
│   └── tasks/
├── todo_project/      # settings, root urls
├── manage.py
└── requirements.txt
```

## Deploying

This app uses SQLite by default (fine for personal use / small deployments).
For production:
1. Set `DEBUG = False` in `settings.py`
2. Set `ALLOWED_HOSTS` to your domain
3. Set a real `SECRET_KEY` via environment variable
4. Switch to PostgreSQL for anything beyond single-user use
5. Run `python manage.py collectstatic`
6. Deploy on Render, Railway, PythonAnywhere, or a VPS with gunicorn + nginx

## UI/UX upgrades
- 🌙 **Dark mode** — toggle in the navbar, persisted across visits, respects system preference by default
- ✨ **Animations** — task cards fade/slide in with a stagger, checkboxes pop when checked, filter/stat cards animate in
- ⚡ **Instant complete toggle** — checking a task uses AJAX (no full page reload), with a toast notification confirming the change
- 📊 **Animated progress ring** — shows your overall completion % on the dashboard

## Part 2 (optional, on request)
- ~~REST API (Django REST Framework)~~ ✅ included below
- ~~Animations & dark mode~~ ✅ included above
- Email/SMS due-date reminders (Celery + Redis)
- Recurring tasks
- Docker + deployment config (Render/Railway ready)

## REST API

A full token-authenticated REST API lives under `/api/`, built with Django REST
Framework. Each user can only see and modify their own tasks/categories.

### Auth

| Action | Endpoint | Method | Body |
|---|---|---|---|
| Register | `/api/auth/register/` | POST | `{"username", "email", "password"}` → returns `{"token", "username"}` |
| Login (get token) | `/api/auth/login/` | POST | `{"username", "password"}` → returns `{"token"}` |
| Current user | `/api/auth/me/` | GET | — |

Send the token on every request after that:
```
Authorization: Token <your-token>
```

### Tasks — `/api/tasks/`
- `GET /api/tasks/` — list (paginated, 50/page)
  - Filter: `?completed=true|false&priority=H|M|L&category=<id>`
  - Search: `?search=keyword` (matches title/description)
  - Sort: `?ordering=due_date` or `-priority`, `created_at`, `title`
- `POST /api/tasks/` — create `{"title", "description", "category", "due_date", "priority", "completed"}`
- `GET /api/tasks/<id>/` — retrieve one
- `PUT` / `PATCH /api/tasks/<id>/` — update
- `DELETE /api/tasks/<id>/` — delete
- `POST /api/tasks/<id>/toggle/` — flip completed status

### Categories — `/api/categories/`
Standard list / create / retrieve / update / delete, scoped to the logged-in user.

### Example (curl)
```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"SuperSecret123!"}'

# Create a task (replace TOKEN)
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Authorization: Token TOKEN" -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","priority":"M","due_date":"2026-07-01"}'

# List pending high-priority tasks
curl "http://127.0.0.1:8000/api/tasks/?completed=false&priority=H" \
  -H "Authorization: Token TOKEN"
```

This is exactly what you'd point a mobile app, a separate React frontend, or
automation scripts at — the web UI and the API share the same data.
