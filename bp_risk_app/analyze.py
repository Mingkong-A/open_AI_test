import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import LabelEncoder

CSV_PATH = r"C:\openAI\SYNTHETIC_PHR_MEDICAL_v4_FINAL_KR_HEADER.csv"
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
ENCODER_PATH = os.path.join(os.path.dirname(__file__), "encoders.json")
STATS_PATH = os.path.join(os.path.dirname(__file__), "static", "stats.json")

df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
print(f"데이터 로드: {len(df)} rows, {len(df.columns)} columns")

df = df.map(lambda x: x.strip() if isinstance(x, str) else x)

for col in df.columns:
    df[col] = df[col].replace('', pd.NA)

nan_counts = df.isna().sum()
if nan_counts.sum() > 0:
    print(f"결측치 발견, 제거 전: {len(df)}")
    df = df.dropna()
    print(f"제거 후: {len(df)}")

label_cols = ["SEX", "SMOKING", "DRINKING", "EXERCISE", "SUBJECTIVE_HEALTH",
              "STRESS_LEVEL", "HYPERTENSION", "DIABETES", "DYSLIPIDEMIA",
              "METABOLIC_SYNDROME", "FAMILY_HISTORY", "MEDICATION",
              "TAKES_ANTIHYPERTENSIVE", "TAKES_DIABETES_MED", "TAKES_LIPID_MED",
              "CARDIO_RISK", "MENOPAUSE", "ASCVD_RISK_LEVEL"]

encoders = {}
for col in label_cols:
    if col in df.columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        encoders[col] = {str(k): int(v) for k, v in zip(le.classes_, le.transform(le.classes_))}

numeric_cols = ["AGE", "SLEEP_HOURS", "LIFESTYLE_RISK_SCORE", "BMI", "WAIST",
                "SBP", "DBP", "GLUCOSE", "HDL", "LDL", "TRIGLYCERIDE",
                "CARDIO_RISK_SCORE", "METABOLIC_SYNDROME_COUNT"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna()
print(f"변환 후 데이터: {len(df)} rows")

feature_cols = ["AGE", "SEX", "SMOKING", "DRINKING", "EXERCISE",
                "SLEEP_HOURS", "STRESS_LEVEL", "SUBJECTIVE_HEALTH",
                "LIFESTYLE_RISK_SCORE", "BMI", "WAIST", "SBP", "DBP",
                "GLUCOSE", "HDL", "LDL", "TRIGLYCERIDE",
                "FAMILY_HISTORY", "MEDICATION"]

target_col = "HYPERTENSION"
hypertension_col = "HYPERTENSION"

available_features = [c for c in feature_cols if c in df.columns]
print(f"사용 특성: {available_features}")

X = df[available_features].copy()

htn_raw = df[hypertension_col]
htn_name_map = {v: k for k, v in encoders[hypertension_col].items()}
htn_labels_original = [htn_name_map[i] for i in sorted(htn_name_map.keys())]

y_binary = (htn_raw != encoders[hypertension_col]["정상"]).astype(int)

print(f"원본 고혈압 레이블: {htn_labels_original}")
print(f"클래스 분포 - 정상: {(y_binary == 0).sum()}, 위험: {(y_binary == 1).sum()}")

X_train, X_test, y_train, y_test = train_test_split(
    X, y_binary, test_size=0.2, random_state=42, stratify=y_binary
)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

print("\n=== 모델 평가 ===")
print(classification_report(y_test, y_pred, target_names=["정상", "위험"]))
auc = roc_auc_score(y_test, y_proba)
print(f"ROC-AUC: {auc:.4f}")

cm = confusion_matrix(y_test, y_pred)
print(f"\n혼동 행렬:\n{cm}")

feature_importance = pd.DataFrame({
    "feature": available_features,
    "importance": model.feature_importances_
}).sort_values("importance", ascending=False)
print(f"\n특성 중요도:\n{feature_importance}")

joblib.dump(model, MODEL_PATH)
with open(ENCODER_PATH, "w", encoding="utf-8") as f:
    json.dump(encoders, f, ensure_ascii=False, indent=2)

stats = {
    "total_samples": len(df),
    "feature_names": available_features,
    "hypertension_dist": df[target_col].value_counts().to_dict(),
    "feature_importance": feature_importance.to_dict(orient="records"),
    "model_auc": round(auc, 4),
    "model_accuracy": round((y_pred == y_test).mean(), 4),
    "target_names": ["정상", "위험"],
    "confusion_matrix": cm.tolist(),
    "correlations": {}
}

corr_features = ["AGE", "BMI", "WAIST", "SBP", "DBP", "GLUCOSE", "HDL", "LDL",
                 "TRIGLYCERIDE", "SLEEP_HOURS", "LIFESTYLE_RISK_SCORE"]
for f in corr_features:
    if f in df.columns:
        corr = df[f].corr(df["CARDIO_RISK_SCORE"])
        stats["correlations"][f] = round(corr, 3)

os.makedirs(os.path.dirname(STATS_PATH), exist_ok=True)
with open(STATS_PATH, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print(f"\n모델 저장: {MODEL_PATH}")
print(f"통계 저장: {STATS_PATH}")
print("완료!")
