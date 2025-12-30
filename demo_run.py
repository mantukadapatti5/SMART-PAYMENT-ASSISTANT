"""Demo runner: load trained model, run predictions on sample transactions, and show spend analysis."""
import os
import pandas as pd
from app.ml.recurring_detector import RecurringDetector
from app.db import TransactionDB


def main():
    root = os.getcwd()
    print("Project root:", root)
    det = RecurringDetector()
    if det.pipeline is None:
        print("No trained model found — using rule-based fallback.")
    sample = pd.read_csv(os.path.join("app", "data", "sample_transactions.csv"))
    transactions = sample.to_dict(orient="records")
    preds = det.predict(transactions)
    print("Sample transactions and recurring predictions:")
    for t, p in zip(transactions, preds):
        print(f"{t['id']}: {t['description']} (${t['amount']}) -> recurring={p}")

    db = TransactionDB(db_path=os.path.join("data", "transactions.db"))
    db.init_db()
    db.insert_transactions(transactions)
    analysis = db.analyze_spend("user_1")
    print("\nSpend analysis for user_1:")
    print(analysis)


if __name__ == "__main__":
    main()
