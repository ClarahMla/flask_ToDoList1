import sqlite3
import tempfile
import os

import pytest

import app as myapp


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_todos.db"
    # Point the app to the temp DB and initialize it
    myapp.DB_PATH = str(db_file)
    myapp.init_db()
    myapp.app.config['TESTING'] = True
    myapp.app.config['WTF_CSRF_ENABLED'] = False
    with myapp.app.test_client() as client:
        yield client


def test_index_loads(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b'Todo List' in rv.data


def test_add_toggle_delete_flow(client):
    # Add a todo
    rv = client.post('/add', data={'title': 'Test Task'}, follow_redirects=True)
    assert rv.status_code == 200
    assert b'Test Task' in rv.data

    # Verify DB entry
    conn = sqlite3.connect(myapp.DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute('SELECT id, title, done FROM todos WHERE title = ?', ('Test Task',)).fetchone()
    assert row is not None
    tid = row['id']
    assert row['done'] == 0
    conn.close()

    # Toggle
    rv = client.post(f'/toggle/{tid}', follow_redirects=True)
    assert rv.status_code == 200
    conn = sqlite3.connect(myapp.DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute('SELECT done FROM todos WHERE id = ?', (tid,)).fetchone()
    assert row['done'] == 1
    conn.close()

    # Delete
    rv = client.post(f'/delete/{tid}', follow_redirects=True)
    assert rv.status_code == 200
    conn = sqlite3.connect(myapp.DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.execute('SELECT COUNT(*) as c FROM todos WHERE id = ?', (tid,)).fetchone()
    assert c['c'] == 0
    conn.close()
