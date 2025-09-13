 from flask import Flask, render_template, request, redirect
import sqlite3
import spacy
from sklearn.linear_model import LinearRegression
import numpy as np

app = Flask(_name_)

# Load NLP model
nlp = spacy.load("en_core_web_sm")

# Database initialization
def init_db():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS expenses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  description TEXT,
                  amount REAL,
                  category TEXT)''')
    conn.commit()
    conn.close()

# Categorize expense using simple NLP keywords
def categorize_expense(description):
    doc = nlp(description.lower())
    if "food" in description or "restaurant" in description:
        return "Food"
    elif "bus" in description or "taxi" in description or "train" in description:
        return "Transport"
    elif "book" in description or "pen" in description:
        return "Education"
    else:
        return "Other"

@app.route("/")
def index():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()
    c.execute("SELECT * FROM expenses")
    expenses = c.fetchall()
    conn.close()

    # Calculate total spending
    total = sum([e[2] for e in expenses])

    return render_template("index.html", expenses=expenses, total=total)

@app.route("/add", methods=["POST"])
def add():
    description = request.form["description"]
    amount = float(request.form["amount"])
    category = categorize_expense(description)

    conn = sqlite3.connect("finance.db")
    c = conn.cursor()
    c.execute("INSERT INTO expenses (description, amount, category) VALUES (?, ?, ?)",
              (description, amount, category))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/predict")
def predict():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()
    c.execute("SELECT id, amount FROM expenses")
    data = c.fetchall()
    conn.close()

    if len(data) < 2:
        return "Not enough data to predict spending."

    # Train simple regression model
    X = np.array([i for i, _ in data]).reshape(-1, 1)
    y = np.array([amt for _, amt in data])
    model = LinearRegression().fit(X, y)

    # Predict next expense
    next_id = np.array([[len(data) + 1]])
    prediction = model.predict(next_id)[0]

    return f"Predicted next expense: {prediction:.2f} currency units"

if _name_ == "_main_":
    init_db()
    app.run(debug=True)