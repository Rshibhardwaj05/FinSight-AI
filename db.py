import sqlite3

DB_NAME = "finance.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        category TEXT,
        description TEXT,
        payment_method TEXT,
        amount REAL
    )
    """)

    conn.commit()
    conn.close()


def insert_expense(date, category, description, payment_method, amount):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO expenses
    (date,category,description,payment_method,amount)
    VALUES (?,?,?,?,?)
    """, (date, category, description, payment_method, amount))

    conn.commit()
    conn.close()


def get_expenses():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM expenses
    """)

    data = cursor.fetchall()

    conn.close()

    return data