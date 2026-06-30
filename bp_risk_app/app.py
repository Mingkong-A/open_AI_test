import os, json, math
import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(title="환자 건강 평가 시스템")

BASE = os.path.dirname(__file__)
CSV_PATH = r"C:\openAI\SYNTHETIC_PHR_MEDICAL_v4_FINAL_KR_HEADER.csv"
MODEL_PATH = os.path.join(BASE, "model.joblib")
ENCODER_PATH = os.path.join(BASE, "encoders.json")
STATS_PATH = os.path.join(BASE, "static", "stats.json")

model = joblib.load(MODEL_PATH)
with open(ENCODER_PATH, "r", encoding="utf-8") as f:
    encoders = json.load(f)
with open(STATS_PATH, "r", encoding="utf-8") as f:
    stats = json.load(f)

df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
df = df.map(lambda x: x.strip() if isinstance(x, str) else x)
for c in df.columns:
    df[c] = df[c].replace("", pd.NA)
df = df.dropna().reset_index(drop=True)

numeric_cols_infer = ["AGE", "SLEEP_HOURS", "LIFESTYLE_RISK_SCORE", "BMI", "WAIST",
                      "SBP", "DBP", "GLUCOSE", "HDL", "LDL", "TRIGLYCERIDE",
                      "CARDIO_RISK_SCORE", "METABOLIC_SYNDROME_COUNT"]
for c in numeric_cols_infer:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce")
df = df.dropna().reset_index(drop=True)

templates = Jinja2Templates(directory=os.path.join(BASE, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE, "static")), name="static")

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def score_bp(sbp, dbp):
    s = 0
    sbp_ideal = 120
    dbp_ideal = 80
    sbp_dev = abs(sbp - sbp_ideal)
    dbp_dev = abs(dbp - dbp_ideal)
    s += max(0, 100 - sbp_dev * 1.2)
    s += max(0, 100 - dbp_dev * 1.8)
    return clamp(s / 2, 0, 100)

def score_bmi(bmi):
    if 18.5 <= bmi <= 23:
        return 100
    if bmi < 18.5:
        return clamp(100 - (18.5 - bmi) * 12, 0, 100)
    if 23 < bmi <= 25:
        return 80 - (bmi - 23) * 10
    if 25 < bmi <= 30:
        return 50 - (bmi - 25) * 6
    return clamp(20 - (bmi - 30) * 4, 0, 100)

def score_glucose(g):
    if 70 <= g <= 100:
        return 100
    if 100 < g <= 126:
        return 70 - (g - 100) * 1.15
    if 126 < g <= 160:
        return 30 - (g - 126) * 0.5
    return clamp(13 - (g - 160) * 0.3, 0, 100)

def score_cholesterol(hdl, ldl, tg):
    h = clamp(100 if hdl >= 60 else 100 - (60 - hdl) * 2.5, 0, 100)
    l = clamp(100 if ldl <= 100 else 100 - (ldl - 100) * 0.6, 0, 100)
    t = clamp(100 if tg <= 150 else 100 - (tg - 150) * 0.3, 0, 100)
    return round(h * 0.35 + l * 0.35 + t * 0.3, 1)

def score_lifestyle(smoking, drinking, exercise, sleep, stress):
    s = 100
    smoke_map = {"비흡연": 0, "과거흡연": 5, "현재흡연": 15}
    s -= smoke_map.get(smoking, 0)
    drink_map = {"안함": 0, "주1~2회": 3, "주1~4회": 5, "주3회 이상": 10}
    s -= drink_map.get(drinking, 0)
    ex_map = {"안함": 15, "주1~2회": 5, "주3~4회": 0, "주5회 이상": 0}
    s -= ex_map.get(exercise, 0)
    if sleep < 5:
        s -= 15
    elif sleep < 6:
        s -= 8
    elif sleep > 9:
        s -= 10
    elif 7 <= sleep <= 8:
        pass
    stress_map = {"낮음": 0, "보통": 3, "높음": 8, "매우 높음": 15}
    s -= stress_map.get(stress, 0)
    return clamp(s, 0, 100)

def score_age(age):
    if age < 30: return 100
    if age < 40: return 90
    if age < 50: return 80
    if age < 60: return 65
    if age < 70: return 50
    return clamp(65 - age, 0, 100)

def calc_health_score(row):
    bp = score_bp(row.get("sbp", row.get("SBP", 120)), row.get("dbp", row.get("DBP", 80)))
    bmi = score_bmi(row.get("bmi", row.get("BMI", 23)))
    glu = score_glucose(row.get("glucose", row.get("GLUCOSE", 90)))
    chol = score_cholesterol(row.get("hdl", row.get("HDL", 60)),
                             row.get("ldl", row.get("LDL", 100)),
                             row.get("triglyceride", row.get("TRIGLYCERIDE", 120)))
    life = score_lifestyle(row.get("smoking", row.get("SMOKING", "비흡연")),
                           row.get("drinking", row.get("DRINKING", "안함")),
                           row.get("exercise", row.get("EXERCISE", "주1~2회")),
                           row.get("sleep_hours", row.get("SLEEP_HOURS", 7)),
                           row.get("stress_level", row.get("STRESS_LEVEL", "보통")))
    age = score_age(row.get("age", row.get("AGE", 40)))
    total = bp * 0.25 + bmi * 0.15 + glu * 0.15 + chol * 0.15 + life * 0.20 + age * 0.10
    return {
        "total": round(total, 1),
        "blood_pressure": round(bp, 1),
        "bmi": round(bmi, 1),
        "blood_sugar": round(glu, 1),
        "cholesterol": round(chol, 1),
        "lifestyle": round(life, 1),
        "age_risk": round(age, 1),
        "grade": "A" if total >= 90 else "B" if total >= 75 else "C" if total >= 55 else "D"
    }

def patient_to_dict(idx):
    row = df.iloc[idx]
    out = {"id": idx}
    for c in df.columns:
        v = row[c]
        if isinstance(v, (int, np.integer)):
            out[c.lower()] = int(v)
        elif isinstance(v, (float, np.floating)):
            out[c.lower()] = round(float(v), 2)
        else:
            out[c.lower()] = str(v)
    score = calc_health_score(out)
    out["health_score"] = score
    return out

@app.get("/api/stats")
def get_stats():
    return stats

@app.get("/api/patients")
def list_patients(page: int = 1, per_page: int = 50, search: str = ""):
    total = len(df)
    mask = range(total)
    if search:
        mask = [i for i in range(total) if search.lower() in str(df.iloc[i].values).lower()]
    total_filtered = len(mask)
    start = (page - 1) * per_page
    end = min(start + per_page, total_filtered)
    page_ids = list(mask)[start:end]
    items = []
    for i in page_ids:
        row = df.iloc[i]
        items.append({
            "id": i,
            "age": int(row["AGE"]),
            "sex": str(row["SEX"]),
            "sbp": int(row["SBP"]),
            "dbp": int(row["DBP"]),
            "bmi": round(float(row["BMI"]), 1),
            "hypertension": str(row["HYPERTENSION"]),
            "cardio_risk": str(row["CARDIO_RISK"]),
            "health_score": calc_health_score({
                "age": int(row["AGE"]), "sbp": int(row["SBP"]), "dbp": int(row["DBP"]),
                "bmi": round(float(row["BMI"]), 1), "glucose": int(row["GLUCOSE"]),
                "hdl": int(row["HDL"]), "ldl": int(row["LDL"]), "triglyceride": int(row["TRIGLYCERIDE"]),
                "smoking": str(row["SMOKING"]), "drinking": str(row["DRINKING"]),
                "exercise": str(row["EXERCISE"]),
                "sleep_hours": round(float(row["SLEEP_HOURS"]), 1),
                "stress_level": str(row["STRESS_LEVEL"])
            })["total"]
        })
    return {"total": total, "total_filtered": total_filtered, "page": page, "per_page": per_page, "items": items}

@app.get("/api/patients/{patient_id}")
def get_patient(patient_id: int):
    if patient_id < 0 or patient_id >= len(df):
        raise HTTPException(404, "환자를 찾을 수 없습니다")
    return patient_to_dict(patient_id)

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
