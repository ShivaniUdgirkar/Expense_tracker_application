# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Commands
- Run the application: `python app.py` (runs on port 5001)
- Install dependencies: `pip install -r requirements.txt`
- Run tests: `pytest`

## Architecture
The project is a Flask-based expense tracker application.

- `app.py`: Main application entry point, defines routes and server settings.
- `database/`: Contains database connection and initialization logic (e.g., `db.py`).
- `templates/`: Jinja2 HTML templates for the frontend.
- `static/`: Static assets including CSS and JavaScript.
- `requirements.txt`: Python project dependencies.
