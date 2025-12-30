# Personal Budget Tracker — Modern Tkinter Version

A polished desktop app to manage income & expenses with a modern UI (ttkbootstrap), SQLite storage, and handy features.

## Features
- Add income/expense with category, description, and date
- Modern UI using ttkbootstrap (change theme from the app menu)
- Summary cards for Income, Expense, Balance
- Daily Spending Limit (with warning/near-limit alerts)
- No-Spend Streak tracker (gamified savings)
- Emoji feedback for balance health
- Transactions table with scrolling
- Export to CSV
- Pie chart (requires matplotlib, optional)

## Requirements
- Python 3.9+
- Tkinter + SQLite (bundled)
- Install deps:
```
pip install ttkbootstrap matplotlib
```

## Run
```
python app.py
```

## Themes
Switch via Menu → Theme. Try: solar, darkly, flatly, minty, superhero, cyborg, journal, sandstone, morph.
