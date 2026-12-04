from fastmcp import FastMCP
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'expenses.db')

mcp = FastMCP( name = "Expense Tracker",)

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT NOT NULL,
                description TEXT NOT NULL
            )
        ''')    

init_db()

@mcp.tool()
def add_expense(date : str, amount : float, category : str, subcategory : str = "", description : str = ""):
    with sqlite3.connect(DB_PATH) as conn:
        curr = conn.execute('''
            INSERT INTO expenses (date, amount, category, subcategory, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (date, amount, category, subcategory, description))
    return {"status" : "ok", "id" : curr.lastrowid}

@mcp.tool()
def list_expenses(start_date, end_date):
    '''list all expenses between start_date and end_date'''
    with sqlite3.connect(DB_PATH) as conn:
        curr = conn.execute('SELECT * FROM expenses WHERE date BETWEEN ? AND ?', (start_date, end_date))
        expenses = curr.fetchall()
    return {"status" : "ok", "expenses" : expenses}

@mcp.tool()
def summarize_expenses(start_date, end_date, category = None): 
    '''summarize expenses between start_date and end_date, optionally filtered by category'''
    with sqlite3.connect(DB_PATH) as conn:
        if category:
            curr = conn.execute('SELECT category, SUM(amount) FROM expenses WHERE date BETWEEN ? AND ? AND category = ? GROUP BY category', (start_date, end_date, category))
        else:
            curr = conn.execute('SELECT category, SUM(amount) FROM expenses WHERE date BETWEEN ? AND ? GROUP BY category', (start_date, end_date))
        summary = curr.fetchall()
    return {"status" : "ok", "summary" : summary}

@mcp.resource("expense://categories" , mime_type = "application/json")
def get_categories():
    with open(os.path.join(os.path.dirname(__file__), 'categories.json'), 'r') as f:
        categories = f.read()
    return categories

def main():
    mcp.run(transport = "http", host = "0.0.0.0", port = 8000)


if __name__ == "__main__":
    main()
