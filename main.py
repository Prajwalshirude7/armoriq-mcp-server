from typing import List
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas
from database import engine, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="ArmorIQ MCP Bank Server")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/account/create")
def create_account(account: schemas.AccountCreate, db: Session = Depends(get_db)):
    if not account.name or not account.name.strip():
        raise HTTPException(status_code=400, detail="Account name is required")
    acc = models.Account(name=account.name.strip(), balance=0.0)
    db.add(acc)
    db.commit()
    db.refresh(acc)
    return {"account_id": acc.id}

@app.post("/account/deposit")
def deposit(req: schemas.TransactionRequest, db: Session = Depends(get_db)):
    acc = db.query(models.Account).filter(models.Account.id == req.account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    acc.balance += req.amount
    db.add(models.Transaction(account_id=req.account_id, type="deposit", amount=req.amount))
    db.commit()
    db.refresh(acc)
    return {"balance": acc.balance}

@app.post("/account/withdraw")
def withdraw(req: schemas.TransactionRequest, db: Session = Depends(get_db)):
    acc = db.query(models.Account).filter(models.Account.id == req.account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    if acc.balance < req.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    acc.balance -= req.amount
    db.add(models.Transaction(account_id=req.account_id, type="withdraw", amount=req.amount))
    db.commit()
    db.refresh(acc)
    return {"balance": acc.balance}

@app.get("/account/balance/{account_id}")
def balance(account_id: int, db: Session = Depends(get_db)):
    acc = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"balance": acc.balance}

@app.get("/account/transactions/{account_id}", response_model=List[schemas.TransactionOut])
def history(account_id: int, db: Session = Depends(get_db)):
    acc = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    txs = db.query(models.Transaction).filter(models.Transaction.account_id == account_id).all()
    return txs
