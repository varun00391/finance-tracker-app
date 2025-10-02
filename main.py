from fastapi import FastAPI, HTTPException
from datetime import datetime
from typing import List, Optional

from db import init_db
from schemas import Transaction, TransactionOut, Summary
from crud import add_transaction_db, get_transactions_db, get_summary_db

app = FastAPI(title="Finance Tracker API", version="1.0")

# Initialize DB on startup
@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/transactions/", response_model=dict)
def add_transaction(transaction: Transaction):
    if transaction.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="Type must be 'income' or 'expense'")
    
    # validate date
    try:
        datetime.strptime(transaction.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Date must be in YYYY-MM-DD format")
    
    add_transaction_db(transaction)
    return {"message": "Transaction added successfully"}

@app.get("/transactions/", response_model=List[TransactionOut])
def get_transactions(category: Optional[str] = None, month: Optional[str] = None):
    return get_transactions_db(category, month)

@app.get("/summary/", response_model=Summary)
def get_summary():
    return get_summary_db()
