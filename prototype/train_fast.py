"""XGBoost 빠른 학습 (3개 모델, 100트리)"""
import numpy as np, pandas as pd, xgboost as xgb, shap, joblib, json, warnings, pathlib
warnings.filterwarnings('ignore')
np.random.seed(42)
n = 3000

d = pd.DataFrame({
    "age": np.random.randint(20, 80, n),
    "gender": np.random.choice([0,1], n),
    "bmi": np.random.normal(23.5, 3.5, n).clip(15,40),
    "smoking": np.random.choice([0,1], n, p=[.8,.2]),
    "stress": np.random.randint(1, 11, n),
    "sleep": np.random.normal(6.5, 1.2, n).clip(3,12),
    "indoor": np.random.normal(8, 3, n).clip(2,16),
    "exercise": np.random.choice([0,1,2], n, p=[.35,.4,.25]),
})
d["vitamin_d"] = (25 - d.gender*3 - d.bmi*0.3 - d.indoor*1.2 + d.exercise*1.5 + np.random.normal(0,5,n)).clip(5,60)
d["iron"] = (80 - d.gender*25 + np.random.normal(0,12,n)).clip(15,180)
d["hdl"] = (52 + d.exercise*3 - d.bmi*0.5 + d.gender*8 + np.random.normal(0,8,n)).clip(25,95)

feat = ["age","gender","bmi","smoking","stress","sleep","indoor","exercise"]
targets = ["vitamin_d","iron","hdl"]

model_dir = pathlib.Path(__file__).parent / "models"
model_dir.mkdir(exist_ok=True)

X_train = d[feat].iloc[:2000]
X_test = d[feat].iloc[2000:]

results = {}
for t in targets:
    print(f"Training {t}...")
    m = xgb.XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42, verbosity=0)
    m.fit(X_train, d[t].iloc[:2000])
    joblib.dump(m, str(model_dir / f"xgb_{t}.pkl"))
    yp = m.predict(X_test)
    r2 = m.score(X_test, d[t].iloc[2000:])
    results[t] = {"mae": round(float(np.mean(np.abs(d[t].iloc[2000:] - yp))), 2), "r2": round(float(r2), 3)}
    print(f"  MAE={results[t]['mae']}, R2={results[t]['r2']}")

# SHAP (vitamin_d만)
print("\nSHAP analysis (vitamin_d)...")
m = joblib.load(str(model_dir / "xgb_vitamin_d.pkl"))
e = shap.TreeExplainer(m)
sv = e.shap_values(X_test.head(50))
imp = pd.DataFrame({"feature": feat, "importance": np.abs(sv).mean(axis=0)}).sort_values("importance", ascending=False)
print("\nSHAP Feature Importance (vitamin_d):")
for _, r in imp.iterrows():
    print(f"  {r['feature']}: {r['importance']:.3f}")

json.dump({"SHAP_feature_importance": imp.to_dict("records"), "results": results},
          open(str(model_dir / "shap_results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"\nDone! Models saved to {model_dir}")
