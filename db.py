import sqlite3
import os
import pandas as pd
from typing import List, Dict


class TransactionDB:
    def __init__(self, db_path="data/transactions.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                date TEXT,
                description TEXT,
                amount REAL,
                category TEXT,
                paid INTEGER DEFAULT 0
            )
            """
        )
        conn.commit()
        conn.close()

    def insert_transactions(self, rows: List[Dict]):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        for r in rows:
            cur.execute(
                "INSERT OR REPLACE INTO transactions (id,user_id,date,description,amount,category,paid) VALUES (?,?,?,?,?,?,?)",
                (
                    r.get("id"),
                    r.get("user_id"),
                    r.get("date"),
                    r.get("description"),
                    r.get("amount"),
                    r.get("category"),
                    r.get("paid", 0),
                ),
            )
        conn.commit()
        conn.close()

    def get_transaction(self, tx_id: str):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT id,user_id,date,description,amount,category,paid FROM transactions WHERE id=?", (tx_id,))
        row = cur.fetchone()
        conn.close()
        return row

    def mark_paid(self, tx_id: str):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("UPDATE transactions SET paid=1 WHERE id=?", (tx_id,))
        conn.commit()
        conn.close()

    def analyze_spend(self, user_id: str):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM transactions WHERE user_id=?", conn, params=(user_id,))
        conn.close()
        if df.empty:
            return {"message": "no transactions"}
        total = df["amount"].sum()
        by_cat = df.groupby("category")["amount"].sum().sort_values(ascending=False).to_dict()
        top_merchants = df.groupby("description")["amount"].sum().sort_values(ascending=False).head(5).to_dict()
        return {"total": float(total), "by_category": by_cat, "top_merchants": top_merchants}

    def recommendations(self, user_id: str):
        # Very simple rule-based recommendations
        analysis = self.analyze_spend(user_id)
        if "message" in analysis:
            return []
        recs = []
        by_cat = analysis.get("by_category", {})
        for cat, amt in list(by_cat.items())[:3]:
            if amt > 50:
                recs.append(f"Reduce {cat} spend by 10% — current ${amt:.2f}")
        if not recs:
            recs.append("No immediate recommendations — track more data for personalised tips.")
        return recs
