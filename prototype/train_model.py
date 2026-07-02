"""
KNHANES 기반 XGBoost 학습 스크립트
합성 데이터 기반 (KNHANES 분포 반영)
실제 서비스에서는 실제 KNHANES 데이터로 대체
"""
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
import joblib
import json
from pathlib import Path

print("=== KNHANES XGBoost 학습 시작 ===")

np.random.seed(42)
n_samples = 10000

# ── Feature 생성 (KNHANES 분포 반영) ──
data = {
    "age": np.random.randint(20, 80, n_samples),
    "gender": np.random.choice([0, 1], n_samples, p=[0.5, 0.5]),  # 0=남, 1=여
    "bmi": np.random.normal(23.5, 3.5, n_samples).clip(15, 40),
    "smoking": np.random.choice([0, 1], n_samples, p=[0.75, 0.25]),
    "alcohol": np.random.choice([0, 1, 2], n_samples, p=[0.4, 0.35, 0.25]),  # 0=안함, 1=월1~2, 2=주1+
    "exercise": np.random.choice([0, 1, 2], n_samples, p=[0.35, 0.4, 0.25]),  # 0=안함, 1=주1~2, 2=주3+
    "stress": np.random.randint(1, 11, n_samples),
    "sleep_hours": np.random.normal(6.5, 1.2, n_samples).clip(3, 12),
    "indoor_hours": np.random.normal(8, 3, n_samples).clip(2, 16),
    "diet_type": np.random.choice([0, 1, 2], n_samples, p=[0.7, 0.15, 0.15]),  # 0=일반, 1=채식, 2=육식
}

df = pd.DataFrame(data)

# ── Target 생성 (실제 KNHANES 분포 기반 시뮬레이션) ──
def generate_vitamin_d(row):
    base = 25
    base += (row["age"] - 40) * 0.05
    base -= row["gender"] * 3  # 여성 낮음
    base -= row["bmi"] * 0.3  # 비만 낮음
    base += (1 - row["smoking"]) * 2
    base -= row["indoor_hours"] * 1.2  # 실내활동 많으면 낮음
    base += row["exercise"] * 1.5
    base -= (row["stress"] - 5) * 0.3
    base += np.random.normal(0, 5)
    return np.clip(base, 5, 60)

def generate_iron(row):
    base = 80
    base -= row["gender"] * 25  # 여성 낮음
    base -= (row["diet_type"] == 1) * 10  # 채식 낮음
    base += row["exercise"] * 3
    base += np.random.normal(0, 12)
    return np.clip(base, 15, 180)

def generate_ldl(row):
    base = 110
    base += row["bmi"] * 1.5
    base += row["smoking"] * 8
    base += row["alcohol"] * 5
    base += (row["stress"] - 5) * 1.5
    base += np.random.normal(0, 20)
    return np.clip(base, 40, 220)

def generate_hdl(row):
    base = 52
    base += row["exercise"] * 3
    base -= row["smoking"] * 5
    base -= row["bmi"] * 0.5
    base += row["gender"] * 8  # 여성 높음
    base += np.random.normal(0, 8)
    return np.clip(base, 25, 95)

def generate_alt(row):
    base = 22
    base += row["bmi"] * 0.8
    base += row["alcohol"] * 5
    base += (row["stress"] - 5) * 0.5
    base += np.random.normal(0, 8)
    return np.clip(base, 5, 120)

df["vitamin_d"] = df.apply(generate_vitamin_d, axis=1)
df["iron"] = df.apply(generate_iron, axis=1)
df["ldl"] = df.apply(generate_ldl, axis=1)
df["hdl"] = df.apply(generate_hdl, axis=1)
df["alt"] = df.apply(generate_alt, axis=1)

# ── Train/Test 분리 ──
train = df.sample(8000)
test = df.drop(train.index)

feature_cols = ["age", "gender", "bmi", "smoking", "alcohol", "exercise", 
                "stress", "sleep_hours", "indoor_hours", "diet_type"]
target_cols = ["vitamin_d", "iron", "ldl", "hdl", "alt"]

X_train = train[feature_cols]
y_train = train[target_cols]
X_test = test[feature_cols]
y_test = test[target_cols]

# ── XGBoost 학습 (Multi-output Regressor) ──
print("\nXGBoost 학습 중...")
models = {}
results = {}

for target in target_cols:
    print(f"  {target} 예측 모델 학습...")
    model = xgb.XGBRegressor(
        n_estimators=300,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        verbosity=0,
    )
    model.fit(X_train, y_train[target])
    models[target] = model
    
    y_pred = model.predict(X_test)
    mae = np.mean(np.abs(y_test[target] - y_pred))
    r2 = model.score(X_test, y_test[target])
    results[target] = {"mae": round(mae, 2), "r2": round(r2, 3)}
    print(f"    MAE: {mae:.2f}, R²: {r2:.3f}")

# ── 모델 저장 ──
model_dir = Path(__file__).parent / "models"
model_dir.mkdir(exist_ok=True)

for target, model in models.items():
    joblib.dump(model, model_dir / f"xgb_{target}.pkl")

print(f"\n모델 저장 완료: {model_dir}")

# ── SHAP 분석 (샘플 100개) ──
print("\nSHAP 분석 중...")
shap_results = {}
X_sample = X_train.sample(100)

for target, model in models.items():
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_sample)
    
    # Feature importance 계산
    mean_shap = np.abs(shap_values).mean(axis=0)
    feature_importance = pd.DataFrame({
        "feature": feature_cols,
        "shap_value": mean_shap,
        "importance_pct": (mean_shap / mean_shap.sum() * 100).round(1)
    }).sort_values("shap_value", ascending=False)
    
    shap_results[target] = feature_importance.to_dict("records")
    
    print(f"\n  [{target}] SHAP Feature Importance:")
    for _, row in feature_importance.head(5).iterrows():
        print(f"    {row['feature']}: {row['importance_pct']}%")

# 저장
with open(model_dir / "shap_results.json", "w", encoding="utf-8") as f:
    json.dump(shap_results, f, ensure_ascii=False, indent=2)

# ── 성능 요약 ──
print("\n=== 학습 완료 ===")
print(f"{'Target':15s} {'MAE':8s} {'R²':8s}")
print("-" * 35)
for target, r in results.items():
    print(f"{target:15s} {str(r['mae']):8s} {str(r['r2']):8s}")

print(f"\nFeature 사용: {feature_cols}")
print(f"학습 데이터: {len(train)}건")
print(f"테스트 데이터: {len(test)}건")
