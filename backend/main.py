```python
from pathlib import Path
from datetime import datetime
import sqlite3

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field
from typing import Literal


# =========================================================
# 1. PATH CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

FRONTEND_DIR = PROJECT_DIR / "frontend"
MODEL_PATH = BASE_DIR / "bank_campaign_final.pkl"
DB_PATH = BASE_DIR / "predictions.db"


# =========================================================
# 2. LOAD MACHINE LEARNING MODEL
# =========================================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

bundle = joblib.load(MODEL_PATH)

model = bundle["model"]
scaler = bundle.get("scaler")
THRESHOLD = float(bundle["threshold"])

FEATURE_COLUMNS = bundle["feature_columns"]
DEFAULTS = bundle.get("defaults", {})
CATEGORICAL_CATEGORIES = bundle.get("categorical_categories", {})

print("Model loaded successfully")
print("Model:", type(model).__name__)
print("Threshold:", THRESHOLD)


# =========================================================
# 3. FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="BankReach API",
    description="Banking Campaign Response Prediction System",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# 4. CONNECT FRONTEND STATIC FILES
# =========================================================

if not FRONTEND_DIR.exists():
    raise FileNotFoundError(f"Frontend folder not found: {FRONTEND_DIR}")

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# =========================================================
# 5. DATABASE CONFIGURATION
# =========================================================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            age INTEGER,
            prediction TEXT,
            subscription TEXT,
            probability REAL,
            threshold REAL,
            priority TEXT,
            input_data TEXT
        )
    """)

    connection.commit()
    connection.close()


initialize_database()


# =========================================================
# 6. CUSTOMER INPUT VALIDATION
# =========================================================

class CustomerInput(BaseModel):

    age: int = Field(ge=18, le=100)

    job: str
    marital: str
    education: str

    default: str
    housing: str
    loan: str

    month: str
    day_of_week: str

    campaign: int = Field(ge=1)
    previous: int = Field(ge=0)

    poutcome: str


# =========================================================
# 7. CREATE MODEL INPUT
# =========================================================

def prepare_input(customer):

    input_data = DEFAULTS.copy()

    input_data.update(customer.model_dump())

    # Add previously contacted information if required.
    if "previously_contacted" in FEATURE_COLUMNS:
        input_data["previously_contacted"] = (
            1 if customer.previous > 0 else 0
        )

    input_frame = pd.DataFrame([input_data])

    # Convert categorical columns using the categories
    # saved during model training.
    for column, categories in CATEGORICAL_CATEGORIES.items():

        if column in input_frame.columns:

            input_frame[column] = pd.Categorical(
                input_frame[column],
                categories=categories
            )

    # One-hot encoding.
    input_frame = pd.get_dummies(input_frame)

    # Keep exactly the columns used during training.
    input_frame = input_frame.reindex(
        columns=FEATURE_COLUMNS,
        fill_value=0
    )

    # Apply saved scaler when available.
    if scaler is not None:

        input_frame = scaler.transform(input_frame)

    return input_frame


# =========================================================
# 8. PRIORITY CLASSIFICATION
# =========================================================

def get_priority(probability):

    if probability >= 0.60:
        return "High"

    elif probability >= THRESHOLD:
        return "Medium"

    return "Low"


# =========================================================
# 9. SAVE PREDICTION HISTORY
# =========================================================

def save_prediction(customer, prediction, probability, priority):

    connection = get_connection()

    connection.execute("""
        INSERT INTO prediction_history (
            created_at,
            age,
            prediction,
            subscription,
            probability,
            threshold,
            priority,
            input_data
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        customer.age,
        prediction,
        prediction,
        probability,
        THRESHOLD,
        priority,
        customer.model_dump_json()
    ))

    connection.commit()
    connection.close()


# =========================================================
# 10. HOME PAGE
# =========================================================

@app.get("/")
def home():

    return FileResponse(FRONTEND_DIR / "index.html")


# =========================================================
# 11. DASHBOARD PAGE
# =========================================================

@app.get("/dashboard")
def dashboard():

    return FileResponse(FRONTEND_DIR / "dashboard.html")


# =========================================================
# 12. HEALTH CHECK
# =========================================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model": type(model).__name__,
        "threshold": THRESHOLD
    }


# =========================================================
# 13. CUSTOMER PREDICTION
# =========================================================

@app.post("/predict")
def predict(customer: CustomerInput):

    try:

        input_frame = prepare_input(customer)

        probabilities = model.predict_proba(input_frame)

        # Find the probability corresponding to class 1 (Yes).
        class_index = list(model.classes_).index(1)

        probability = float(probabilities[0][class_index]) * 100

        if probability >= THRESHOLD * 100:
            prediction = "Yes"
        else:
            prediction = "No"

        priority = get_priority(probability / 100)

        save_prediction(
            customer,
            prediction,
            probability,
            priority
        )

        return {
            "success": True,
            "prediction": prediction,
            "subscription": prediction,
            "probability": round(probability, 2),
            "threshold": round(THRESHOLD * 100, 2),
            "priority": priority,
            "recommendation": (
                "Contact this customer first."
                if priority == "High"
                else "Consider contacting this customer."
                if priority == "Medium"
                else "Contact this customer later."
            )
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )


# =========================================================
# 14. GET PREDICTION HISTORY
# =========================================================

@app.get("/history")
def get_history(limit: int = 10):

    connection = get_connection()

    records = connection.execute("""
        SELECT *
        FROM prediction_history
        ORDER BY id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    connection.close()

    return {
        "success": True,
        "history": [dict(record) for record in records]
    }


# =========================================================
# 15. DELETE PREDICTION HISTORY
# =========================================================

@app.delete("/history")
def delete_history():

    connection = get_connection()

    connection.execute("DELETE FROM prediction_history")

    connection.commit()
    connection.close()

    return {
        "success": True,
        "message": "Prediction history cleared successfully."
    }


# =========================================================
# 16. DASHBOARD ANALYTICS
# =========================================================

@app.get("/analytics")
def get_analytics():

    connection = get_connection()

    records = connection.execute("""
        SELECT *
        FROM prediction_history
        ORDER BY id ASC
    """).fetchall()

    connection.close()

    records = [dict(record) for record in records]

    total = len(records)

    yes_count = sum(
        1 for record in records
        if record["subscription"] == "Yes"
    )

    no_count = total - yes_count

    high_count = sum(
        1 for record in records
        if record["priority"] == "High"
    )

    medium_count = sum(
        1 for record in records
        if record["priority"] == "Medium"
    )

    low_count = sum(
        1 for record in records
        if record["priority"] == "Low"
    )

    average_probability = (
        sum(record["probability"] for record in records) / total
        if total > 0 else 0
    )

    # Daily prediction activity.
    daily_activity = {}

    for record in records:

        date = record["created_at"][:10]

        if date not in daily_activity:
            daily_activity[date] = {
                "yes": 0,
                "no": 0
            }

        if record["subscription"] == "Yes":
            daily_activity[date]["yes"] += 1
        else:
            daily_activity[date]["no"] += 1

    # Last seven dates with prediction activity.
    dates = sorted(daily_activity.keys())[-7:]

    return {
        "success": True,

        "total_predictions": total,
        "yes_count": yes_count,
        "no_count": no_count,

        "average_probability": round(average_probability, 2),

        "priority": {
            "high": high_count,
            "medium": medium_count,
            "low": low_count
        },

        "activity": {
            "labels": dates,
            "yes": [
                daily_activity[date]["yes"]
                for date in dates
            ],
            "no": [
                daily_activity[date]["no"]
                for date in dates
            ]
        }
    }
```
