import sqlite3
from db import get_connection
from schemas import Transaction, Summary

def add_transaction_db(tx: Transaction):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO transactions (amount, type, category, date, note)
    VALUES (?, ?, ?, ?, ?)
    """, (tx.amount, tx.type, tx.category, tx.date, tx.note))
    conn.commit()
    conn.close()

def get_transactions_db(category=None, month=None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT id, amount, type, category, date, note FROM transactions WHERE 1=1"
    params = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if month:
        query += " AND strftime('%Y-%m', date) = ?"
        params.append(month)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(zip(["id","amount","type","category","date","note"], row)) for row in rows]

def get_summary_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='income'")
    total_income = cursor.fetchone()[0] or 0
    
    cursor.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
    total_expenses = cursor.fetchone()[0] or 0
    
    balance = total_income - total_expenses
    conn.close()
    return Summary(total_income=total_income, total_expenses=total_expenses, balance=balance)
