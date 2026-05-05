# ✂ SNIP — URL Shortener

A full-stack URL shortener built with Django REST Framework, featuring a beautiful dark UI, JWT authentication, click analytics, and one-click Render deployment.

## Features
- 🔗 Shorten any URL instantly (no account needed)
- 🔐 JWT authentication — register & login
- 🎯 Custom short codes
- 📊 Click analytics per link
- 🖥️ Beautiful dark UI served from Django
- 🚀 One-click deploy to Render with free PostgreSQL

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/register/` | None | Create account |
| POST | `/api/token/` | None | Login → get JWT tokens |
| POST | `/api/token/refresh/` | None | Refresh access token |
| POST | `/api/shorten/` | Optional | Shorten a URL |
| GET | `/<short_code>/` | None | Redirect to original URL |
| GET | `/api/stats/<short_code>/` | None | View click analytics |
| GET | `/api/my-links/` | Required | List your links |

## Local Development

```bash
# 1. Clone and enter
git clone <your-repo-url>
cd url-shortener

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup environment
copy .env.example .env       # Windows
# cp .env.example .env       # Mac/Linux

# 5. Run migrations
python manage.py migrate

# 6. Start server
python manage.py runserver

# Visit: http://127.0.0.1:8000
```

## Deploy to Render (Free)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → **New** → **Blueprint**
3. Connect your GitHub repo — Render reads `render.yaml` automatically
4. After deploy, set two environment variables in Render dashboard:
   - `BASE_URL` → `https://your-app-name.onrender.com`
   - `ALLOWED_HOSTS` → `your-app-name.onrender.com`
5. Done! 🎉

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key (required in production) | insecure dev key |
| `DEBUG` | Enable debug mode | `False` |
| `DATABASE_URL` | Postgres/SQLite connection URL | SQLite locally |
| `BASE_URL` | Public base URL for generating short links | `http://localhost:8000` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `*` |

## Project Structure

```
url-shortener/
├── manage.py
├── requirements.txt
├── Procfile
├── render.yaml
├── .env.example
├── templates/
│   └── index.html          ← Full frontend UI
├── urlshortener/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── shortener/
    ├── models.py            ← ShortenedURL, Click
    ├── views.py             ← API views
    ├── serializers.py
    ├── urls.py
    └── utils.py             ← Cache helpers, code generator
```
