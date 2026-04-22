
from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
DB_PATH = os.path.join(os.path.dirname(__file__), 'expenses.db')


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            monthly_income REAL DEFAULT 0
        )''')
        c.execute('''CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )''')
        conn.commit()


@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_pw = generate_password_hash(password)
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            try:
                c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
                conn.commit()
                flash('Registration successful. Please log in.', 'success')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('Username already exists.', 'danger')
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute('SELECT id, password, monthly_income FROM users WHERE username = ?', (username,))
            user = c.fetchone()
            if user and check_password_hash(user[1], password):
                session['user_id'] = user[0]
                session['username'] = username
                session['monthly_income'] = user[2] or 0
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid username or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('SELECT monthly_income FROM users WHERE id = ?', (user_id,))
        result = c.fetchone()
        monthly_income = float(result[0]) if result and result[0] else 0
        session['monthly_income'] = monthly_income
        c.execute('SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC', (user_id,))
        expenses = c.fetchall()
        c.execute('SELECT category, SUM(amount) FROM expenses WHERE user_id = ? GROUP BY category', (user_id,))
        chart_data = c.fetchall()
        c.execute('SELECT SUM(amount) FROM expenses WHERE user_id = ?', (user_id,))
        total_expenses = float(c.fetchone()[0] or 0)
    return render_template('dashboard.html', 
                           expenses=expenses, 
                           chart_data=chart_data,
                           monthly_income=monthly_income,
                           total_expenses=total_expenses,
                           username=session.get('username'))


@app.route('/set-income', methods=['POST'])
def set_income():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    # Check if income is already set (nonzero)
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('SELECT monthly_income FROM users WHERE id = ?', (user_id,))
        result = c.fetchone()
        current_income = float(result[0]) if result and result[0] else 0
        if current_income > 0:
            flash('Income can only be set once. Contact admin to change.', 'danger')
            return redirect(url_for('dashboard'))
        try:
            monthly_income = float(request.form['monthly_income'])
        except (ValueError, TypeError):
            flash('Income must be a valid number.', 'danger')
            return redirect(url_for('dashboard'))
        c.execute('UPDATE users SET monthly_income = ? WHERE id = ?', (monthly_income, user_id))
        conn.commit()
    session['monthly_income'] = monthly_income
    flash('Monthly income set successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/add-expense', methods=['POST'])
def add_expense():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    title = request.form['title']
    amount_raw = request.form['amount']
    try:
        amount = float(amount_raw)
    except (ValueError, TypeError):
        flash('Amount must be a valid number.', 'danger')
        return redirect(url_for('dashboard'))
    category = request.form['category']
    date = request.form['date']
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('INSERT INTO expenses (user_id, title, amount, category, date) VALUES (?, ?, ?, ?, ?)',
                  (user_id, title, amount, category, date))
        conn.commit()
    flash('Expense added successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/delete-expense/<int:expense_id>')
def delete_expense(expense_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user_id = session['user_id']
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('DELETE FROM expenses WHERE id = ? AND user_id = ?', (expense_id, user_id))
        conn.commit()
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('dashboard'))


@app.route('/api/chart-data')
def chart_data():
    if 'user_id' not in session:
        return jsonify({'income': 0, 'expenses': 0})
    user_id = session['user_id']
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute('SELECT monthly_income FROM users WHERE id = ?', (user_id,))
        income = float(c.fetchone()[0] or 0)
        c.execute('SELECT SUM(amount) FROM expenses WHERE user_id = ?', (user_id,))
        expenses = float(c.fetchone()[0] or 0)
    return jsonify({'income': income, 'expenses': expenses})


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
