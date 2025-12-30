"""Train a demo recurring-payment model using synthetic data."""
import pandas as pd
import numpy as np
import os
from app.ml.recurring_detector import RecurringDetector


def make_synthetic(n=500):
    np.random.seed(0)
    descriptions = [
        "Netflix subscription",
        "Spotify monthly",
        "Starbucks coffee",
        "Electricity bill",
        "Gym membership",
        "Amazon purchase",
        "Mobile recharge",
        "Water bill",
        "Uber ride",
        "Gym membership monthly",
    ]
    rows = []
    for i in range(n):
        desc = np.random.choice(descriptions, p=[0.08,0.08,0.15,0.07,0.07,0.2,0.1,0.05,0.15,0.05])
        if "subscription" in desc or "monthly" in desc or "membership" in desc:
            label = 1
            amount = np.random.uniform(5, 30)
        elif "bill" in desc:
            label = 1 if np.random.rand() < 0.8 else 0
            amount = np.random.uniform(20, 200)
        else:
            label = 0
            amount = np.random.uniform(2, 150)
        day = np.random.randint(1, 28)
        rows.append({"description": desc, "amount": amount, "day": day, "label": label})
    return pd.DataFrame(rows)


def main():
    df = make_synthetic(800)
    det = RecurringDetector()
    det.train(df)
    print("Model trained and saved to models/recurring_model.pkl")


if __name__ == "__main__":
    main()
