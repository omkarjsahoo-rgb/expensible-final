# Expense Tracker

A full-featured expense tracker web app with user authentication, monthly income tracking, and visual analytics.

## Features
- User registration and login (each user has their own data)
- Set and update monthly income
- Add, view, and delete expenses
- **Bar chart** showing income vs expenses
- **Doughnut chart** showing expenses by category
- Balance calculation (Income - Expenses)
- Responsive UI with Tailwind CSS

## Tech Stack
- Flask (Python)
- SQLite
- Tailwind CSS
- Chart.js

## Setup

1. **Install dependencies**
   ```bash
   pip install flask werkzeug
   ```

2. **Run the app**
   ```bash
   python app/app.py
   ```

3. **Open in browser**
   Visit [http://127.0.0.1:5000](http://127.0.0.1:5000)

## User Flow
1. **Register** - Create a new account
2. **Login** - Sign in to your account
3. **Set Income** - Enter your monthly income on the dashboard
4. **Add Expenses** - Add expense entries with title, amount, category, and date
5. **View Charts** - See income vs expenses bar chart and category breakdown

## Folder Structure
- `app/app.py` - Flask backend with all routes
- `app/templates/login.html` - Login page
- `app/templates/register.html` - Registration page
- `app/templates/dashboard.html` - Main dashboard with charts

---

*Built with Flask, SQLite, Tailwind CSS, and Chart.js.*
