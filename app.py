import functools
import hmac
import re
import secrets
import click
import os
import math
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import config
from db import get_db, close_db

app = Flask(__name__)
env = os.environ.get("FLASK_ENV", "development").lower()
app.config.from_object(config.get(env, config["development"]))
app.teardown_appcontext(close_db)

limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
    headers_enabled=True,
)

@app.before_request
def handle_csrf():
    if request.method in ('POST', 'PUT', 'DELETE', 'PATCH'):
        token = request.form.get('csrf_token') or request.headers.get('X-CSRF-Token')
        expected = session.get('csrf_token')
        if not token or not expected or not hmac.compare_digest(token, expected):
            abort(400, description="CSRF validation failed: missing or invalid token.")

    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)

@app.after_request
def set_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; "
        "img-src 'self' data:; "
        "frame-ancestors 'none';"
    )
    return response

@app.context_processor
def inject_csrf_token():
    return dict(csrf_token=lambda: session.get('csrf_token', ''))

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if session.get('user_id') is None:
            flash('Please log in to access this page.', 'info')
            return redirect(url_for('login'))
        return view(**kwargs)
    return wrapped_view

@app.route('/')
def index():
    if session.get('user_id'):
        return redirect(url_for('notes'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        db = get_db()
        error = None

        if not username:
            error = 'Username is required.'
        elif not (3 <= len(username) <= 30):
            error = 'Username must be between 3 and 30 characters.'
        elif not re.match(r'^[a-zA-Z0-9_]+$', username):
            error = 'Username can only contain letters, numbers, and underscores.'
        elif not password:
            error = 'Password is required.'
        elif len(password) < 8:
            error = 'Password must be at least 8 characters long.'
        elif len(password) > 128:
            error = 'Password cannot exceed 128 characters.'

        if error is None:
            try:
                hashed_password = generate_password_hash(password)
                db.execute(
                    'INSERT INTO users (username, password) VALUES (?, ?)',
                    (username, hashed_password)
                )
                db.commit()
                flash('Account created! Please log in.', 'success')
                return redirect(url_for('login'))
            except db.IntegrityError:
                error = f'User "{username}" is already registered.'

        flash(error, 'danger')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("10 per minute")
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        db = get_db()
        error = None

        user = db.execute(
            'SELECT * FROM users WHERE username = ?',
            (username,)
        ).fetchone()

        if user is None or not check_password_hash(user['password'], password):
            error = 'Invalid username or password.'
        else:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['csrf_token'] = secrets.token_hex(32)
            flash('Welcome back!', 'success')
            return redirect(url_for('notes'))

        flash(error, 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/notes', methods=['GET', 'POST'])
@login_required
def notes():
    db = get_db()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        error = None

        if not title:
            error = 'Title is required.'
        elif len(title) > 100:
            error = 'Title cannot exceed 100 characters.'
        elif len(content) > 5000:
            error = 'Content cannot exceed 5000 characters.'

        if error is None:
            db.execute(
                'INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)',
                (session['user_id'], title, content)
            )
            db.commit()
            flash('Note saved successfully.', 'success')
            return redirect(url_for('notes'))

        flash(error, 'danger')

    search_query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    if page < 1:
        page = 1
    per_page = 6
    offset = (page - 1) * per_page

    if search_query:
        total_notes = db.execute(
            'SELECT COUNT(*) FROM notes WHERE user_id = ? AND title LIKE ?',
            (session['user_id'], f'%{search_query}%')
        ).fetchone()[0]
        user_notes = db.execute(
            'SELECT * FROM notes WHERE user_id = ? AND title LIKE ? ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?',
            (session['user_id'], f'%{search_query}%', per_page, offset)
        ).fetchall()
    else:
        total_notes = db.execute(
            'SELECT COUNT(*) FROM notes WHERE user_id = ?',
            (session['user_id'],)
        ).fetchone()[0]
        user_notes = db.execute(
            'SELECT * FROM notes WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?',
            (session['user_id'], per_page, offset)
        ).fetchall()

    total_pages = max(1, math.ceil(total_notes / per_page))

    return render_template(
        'notes.html',
        notes=user_notes,
        search_query=search_query,
        page=page,
        total_pages=total_pages,
        total_notes=total_notes
    )

@app.route('/notes/<int:note_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_note(note_id):
    db = get_db()
    note = db.execute(
        'SELECT * FROM notes WHERE id = ? AND user_id = ?',
        (note_id, session['user_id'])
    ).fetchone()

    if note is None:
        abort(404)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        error = None

        if not title:
            error = 'Title is required.'
        elif len(title) > 100:
            error = 'Title cannot exceed 100 characters.'
        elif len(content) > 5000:
            error = 'Content cannot exceed 5000 characters.'

        if error is None:
            db.execute(
                'UPDATE notes SET title = ?, content = ? WHERE id = ? AND user_id = ?',
                (title, content, note_id, session['user_id'])
            )
            db.commit()
            flash('Note updated successfully.', 'success')
            return redirect(url_for('notes'))

        flash(error, 'danger')

    return render_template('edit_note.html', note=note)

@app.route('/notes/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    db = get_db()
    db.execute(
        'DELETE FROM notes WHERE id = ? AND user_id = ?',
        (note_id, session['user_id'])
    )
    db.commit()
    flash('Note deleted.', 'info')
    return redirect(url_for('notes'))

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "service": "securenotes",
        "version": "0.1.0"
    })

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.cli.command('init-db')
def init_db_command():
    """Create database tables from schema.sql.

    Run with:  flask init-db
    """
    from db import init_db, DATABASE
    db_path = app.config.get('DATABASE', DATABASE)
    init_db(db_path)
    click.echo(f'✅  Database initialised at: {db_path}')

if __name__ == '__main__':
    from db import init_db, DATABASE
    db_path = app.config.get('DATABASE', DATABASE)
    if not os.path.exists(db_path):
        with app.app_context():
            init_db(db_path)
        print(f"Database initialized at {db_path}")
    app.run(port=5000)
