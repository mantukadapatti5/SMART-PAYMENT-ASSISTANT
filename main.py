from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .models import DetectRequest, OneClickRequest, SpendRequest
from .ml.recurring_detector import RecurringDetector
from .db import TransactionDB
import os

app = FastAPI(title="Smart Payment Assistant")

# Serve a minimal frontend from app/static
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

db = TransactionDB(db_path="data/transactions.db")
detector = RecurringDetector()


@app.on_event("startup")
def startup():
    db.init_db()


@app.post("/detect_recurring")
def detect_recurring(req: DetectRequest):
    transactions = [t.dict() for t in req.transactions]
    preds = detector.predict(transactions)
    return {"predictions": preds}


@app.post("/one_click_pay")
def one_click_pay(req: OneClickRequest):
    # This is a simulated payment action. Integrate a real gateway for production.
    tx = db.get_transaction(req.transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    # Mark as paid in DB (simulated)
    db.mark_paid(req.transaction_id)
    return {"status": "success", "transaction_id": req.transaction_id}


@app.post("/spend_analysis")
def spend_analysis(req: SpendRequest):
    # Simple analysis using stored transactions
    res = db.analyze_spend(req.user_id)
    return res


@app.post("/recommendations")
def recommendations(req: SpendRequest):
    recs = db.recommendations(req.user_id)
    return {"recommendations": recs}


@app.get("/")
def root():
    index_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "UI not found. Create app/static/index.html to enable frontend."}
