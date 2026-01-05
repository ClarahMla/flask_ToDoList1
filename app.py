from flask import Flask, render_template, request, redirect, url_for, g, flash
import sqlite3
import os

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, 'todos.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT NOT NULL,
        done INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    )''')
    # If existing todos table lacked user_id, add the column
    cols = [r[1] for r in conn.execute("PRAGMA table_info(todos)").fetchall()]
    if 'user_id' not in cols:
        try:
            conn.execute('ALTER TABLE todos ADD COLUMN user_id INTEGER')
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()

app = Flask(__name__, template_folder='template')
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret')

# initialize DB once at import time
init_db()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/')
def index():
    db = get_db()
    cur = db.execute('SELECT id, title, done FROM todos ORDER BY id DESC')
    todos = cur.fetchall()
    return render_template('index.html', todos=todos)

@app.route('/add', methods=['POST'])
def add():
    title = request.form.get('title', '').strip()
    if title:
        db = get_db()
        db.execute('INSERT INTO todos (title, done) VALUES (?, 0)', (title,))
        db.commit()
    return redirect(url_for('index'))

@app.route('/toggle/<int:todo_id>', methods=['POST'])
def toggle(todo_id):
    db = get_db()
    cur = db.execute('SELECT done FROM todos WHERE id = ?', (todo_id,))
    row = cur.fetchone()
    if row is not None:
        new = 0 if row['done'] else 1
        db.execute('UPDATE todos SET done = ? WHERE id = ?', (new, todo_id))
        db.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:todo_id>', methods=['POST'])
def delete(todo_id):
    db = get_db()
    db.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    db.commit()
    return redirect(url_for('index'))


# Authentication removed per request — registration/login/logout endpoints removed

if __name__ == '__main__':
    app.run(debug=True)