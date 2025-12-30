import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from typing import List, Dict


class RecurringDetector:
    def __init__(self, model_path="models/recurring_model.pkl"):
        self.model_path = model_path
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.pipeline = None
        if os.path.exists(self.model_path):
            self.pipeline = joblib.load(self.model_path)

    def train(self, df: pd.DataFrame):
        # Expect df with columns: description, amount, day, label
        df = df.fillna("")
        X_text = df["description"].astype(str)
        X_num = df[["amount", "day"]].astype(float)
        y = df["label"].astype(int)
        tf = TfidfVectorizer(ngram_range=(1, 2), max_features=1000)
        clf = RandomForestClassifier(n_estimators=100, random_state=42)
        from sklearn.base import TransformerMixin, BaseEstimator
        class TextSelector(TransformerMixin, BaseEstimator):
            def fit(self, X, y=None):
                return self
            def transform(self, X):
                return X

        # We'll build a simple pipeline that vectorizes text and combines numeric features
        from sklearn.compose import ColumnTransformer
        pre = ColumnTransformer([
            ("tfidf", tf, 0),
            ("num", "passthrough", [1, 2]),
        ])

        combined = Pipeline([
            ("pre", pre),
            ("clf", clf),
        ])

        # prepare training array: 0:text, 1:amount,2:day
        arr_text = X_text.values.reshape(-1, 1)
        arr_num = X_num.values
        X_combined = np.concatenate([arr_text, arr_num.astype(object)], axis=1)

        combined.fit(X_combined, y)
        self.pipeline = combined
        joblib.dump(self.pipeline, self.model_path)

    def predict(self, transactions: List[Dict]):
        if self.pipeline is None:
            # fallback rule-based detector
            return [self._rule_based(t) for t in transactions]
        rows = []
        for t in transactions:
            desc = t.get("description", "")
            amount = float(t.get("amount", 0))
            # crude day extraction from date
            date = t.get("date", "1970-01-01")
            try:
                day = int(date.split("-")[2])
            except Exception:
                day = 1
            rows.append([desc, amount, day])
        X = np.array(rows, dtype=object)
        preds = self.pipeline.predict(X)
        return [bool(int(p)) for p in preds]

    def _rule_based(self, t: Dict):
        desc = t.get("description", "").lower()
        amount = abs(float(t.get("amount", 0)))
        # Common subscription keywords
        subs = ["subscription", "monthly", "monthly charge", "recurring", "membership", "auto-renew"]
        if any(k in desc for k in subs):
            return True
        # repeat small amounts frequently => recurring
        if amount < 100 and any(k in desc for k in ["netflix", "spotify", "gym", "amazon prime", "slack"]):
            return True
        return False
