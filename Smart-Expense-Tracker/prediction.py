
import pandas as pd
from sklearn.linear_model import LinearRegression

def predict_expense(df):
    expenses = df[df["type"] == "Expense"].copy()

    if len(expenses) < 2:
        return None

    expenses["date"] = pd.to_datetime(expenses["date"])
    expenses["day_number"] = (
        expenses["date"] - expenses["date"].min()
    ).dt.days

    if expenses["day_number"].nunique() < 2:
        return None

    X = expenses[["day_number"]]
    y = expenses["amount"]

    model = LinearRegression()
    model.fit(X, y)

    next_day = [[expenses["day_number"].max() + 1]]
    prediction = model.predict(next_day)

    return max(0, round(float(prediction[0]), 2))