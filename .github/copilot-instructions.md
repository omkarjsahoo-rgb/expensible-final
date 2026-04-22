# Expense Tracker - Custom Instructions

## Project Overview
- **Project Type:** Python Flask Web Application
- **Tech Stack:** Flask, SQLite, Tailwind CSS, Chart.js
- **Purpose:** Personal expense tracking with user authentication, income management, and visual analytics

## Key Features
- User registration and login (each user has their own data)
- Monthly income tracking and management
- Add, view, and delete expenses
- Bar chart showing income vs expenses
- Doughnut chart showing expenses by category
- Balance calculation (Income - Expenses)

## Running the App
```powershell
.venv\Scripts\python.exe app/app.py
```
Then open http://127.0.0.1:5000 in your browser.

## Important Notes
- Database: SQLite (expenses.db in app/ folder)
- Secret key: 'your_secret_key_here' (change in production)
- Tailwind CSS and Chart.js loaded via CDN
- Debug mode enabled for development