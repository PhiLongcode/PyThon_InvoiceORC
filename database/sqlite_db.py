import sqlite3

DB_NAME = "invoices.db"

def create_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        file_name TEXT,
        invoice_number TEXT,
        invoice_date TEXT,
        total_amount REAL
    )
    """)

    conn.commit()
    conn.close()


def insert_invoice(data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO invoices (file_name, invoice_number, invoice_date, total_amount)
    VALUES (?, ?, ?, ?)
    """, (
        data["file_name"],
        data["invoice_number"],
        data["invoice_date"],
        data["total_amount"]
    ))

    conn.commit()
    conn.close()
