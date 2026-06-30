import os
import json
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI(title="혈압 위험 예측 시스템")

BASE = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE, "model.joblib")
ENCODER_PATH = os.path.join(BASE, "encoders.json")
STATS_PATH = os.path.join(BASE, "static", "stats.json")

model = joblib.load(MODEL_PATH)
with open(ENCODER_PATH, "r", encoding="utf-8") as f:
    encoders = json.load(f)
with open(STATS_PATH, "r", encoding="utf-8") as f:
    stats = json.load(f)

templates = Jinja2Templates(directory=os.path.join(BASE, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

FEATURE_ORDER = stats["feature_names"]

class PredictionInput(BaseModel):
    AGE: float
    SEX: str
    SMOKING: str
    DRINKING: str
    EXERCISE: str
    SLEEP_HOURS: float
    STRESS_LEVEL: str
    SUBJECTIVE_HEALTH: str
    LIFESTYLE_RISK_SCORE: float
    BMI: float
    WAIST: float
    SBP: float
    DBP: float
    GLUCOSE: float
    HDL: float
    LDL: float
    TRIGLYCERIDE: float
    FAMILY_HISTORY: str
    MEDICATION: str

    class Config:
        json_schema_extra = {
            "example": {
                "AGE": 55, "SEX": "남성", "SMOKING": "비흡연", "DRINKING": "안함",
                "EXERCISE": "주1~2회", "SLEEP_HOURS": 7.0, "STRESS_LEVEL": "보통",
                "SUBJECTIVE_HEALTH": "보통", "LIFESTYLE_RISK_SCORE": 1,
                "BMI": 24.5, "WAIST": 85, "SBP": 130, "DBP": 85,
                "GLUCOSE": 100, "HDL": 55, "LDL": 130, "TRIGLYCERIDE": 150,
                "FAMILY_HISTORY": "없음", "MEDICATION": "없음"
            }
        }

def standardize_value(value):
    if isinstance(value, str):
        value = value.strip()
    return value

@app.get("/api/stats")
def get_stats():
    return stats

@app.post("/api/predict")
def predict(input_data: PredictionInput):
    data = input_data.model_dump()
    row = {}
    for col in FEATURE_ORDER:
        raw = data.get(col, 0)
        raw = standardize_value(raw)
        if col in encoders:
            encoder_map = encoders[col]
            if raw in encoder_map:
                row[col] = encoder_map[raw]
            else:
                row[col] = 0
        else:
            try:
                row[col] = float(raw)
            except (ValueError, TypeError):
                row[col] = 0.0

    df = pd.DataFrame([row])
    proba = model.predict_proba(df)[0, 1]
    pred = int(model.predict(df)[0])

    risk_level = "낮음" if pred == 0 else "위험"
    if proba >= 0.7:
        risk_level = "높은 위험"
    elif proba >= 0.3:
        risk_level = "경계"

    return {
        "prediction": int(pred),
        "probability": round(float(proba), 4),
        "risk_level": risk_level,
        "message": (
            "혈압 위험이 낮습니다. 현재 상태를 유지하세요." if pred == 0
            else "혈압 위험이 감지되었습니다. 전문의 상담을 권장합니다."
        )
    }

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
