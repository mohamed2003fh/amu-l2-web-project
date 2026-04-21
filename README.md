# AIFinder

AIFinder is a Flask-based coursework project for discovering, browsing, and reviewing AI tools. The application exposes catalog pages, categories, search, favorites, user accounts, and review flows on top of a relational database.

## What the project includes

- Tool catalog with categories and detail pages
- Search by tool name or description
- User signup and login
- Favorites management
- Review and rating workflow
- Database seed / ingestion script for external AI-tool data

## Stack

- Python 3
- Flask
- SQLAlchemy
- Flask-Migrate
- Jinja templates

## Project structure

```text
amu-l2-web-project/
├── server.py
├── models.py
├── data_model.py
├── apidbfilling.py
├── migrations/
├── templates/
└── static/
```

## Local setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app server db upgrade
python server.py
```

By default the project uses a local SQLite database. To point the app at another database, configure:

```env
SECRET_KEY=change-me-in-production
DATABASE_URL=sqlite:///aifinder.db
```

## Security note

This repository no longer ships with committed local databases, virtual environments, IDE metadata, or hardcoded deployment credentials. Use local environment variables for any non-development configuration.

## Status

This is an academic project kept online as a portfolio artifact and reference implementation.
