from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Create database
conn = sqlite3.connect('database.db')

conn.execute('''
CREATE TABLE IF NOT EXISTS bugs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    priority TEXT,
    status TEXT,
    created_at TEXT
)
''')

conn.close()


# Home Page
@app.route('/')
def home():
    return render_template('index.html')


# Add Bug
@app.route('/add', methods=['POST'])
def add_bug():

    title = request.form['title']
    description = request.form['description']
    priority = request.form['priority']

    created_at = datetime.now().strftime("%d-%m-%Y %H:%M")

    conn = sqlite3.connect('database.db')

    conn.execute(
        '''
        INSERT INTO bugs
        (title, description, priority, status, created_at)
        VALUES(?,?,?,?,?)
        ''',
        (title, description, priority, "Open", created_at)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Dashboard
@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('database.db')

    search = request.args.get('search')

    if search:
        bugs = conn.execute(
            "SELECT * FROM bugs WHERE title LIKE ?",
            ('%' + search + '%',)
        ).fetchall()

    else:
        bugs = conn.execute(
            "SELECT * FROM bugs"
        ).fetchall()

    conn.close()

    total = len(bugs)

    open_bugs = len([b for b in bugs if b[4] == "Open"])

    closed_bugs = len([b for b in bugs if b[4] == "Closed"])

    high_priority = len([b for b in bugs if b[3] == "High"])

    return render_template(
        'dashboard.html',
        bugs=bugs,
        total=total,
        open_bugs=open_bugs,
        closed_bugs=closed_bugs,
        high_priority=high_priority
    )


# Close Bug
@app.route('/close/<int:id>')
def close_bug(id):

    conn = sqlite3.connect('database.db')

    conn.execute(
        "UPDATE bugs SET status='Closed' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Delete Bug
@app.route('/delete/<int:id>')
def delete_bug(id):

    conn = sqlite3.connect('database.db')

    conn.execute(
        "DELETE FROM bugs WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Run App
if __name__ == '__main__':
    app.run(debug=True)