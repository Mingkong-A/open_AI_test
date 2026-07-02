import json
r = json.load(open("D:/opencodeAI/prototype/models/shap_results.json", encoding="utf-8"))

print("===== XGBoost 학습 결과 =====")
print()

print("1. 모델 성능")
for target, metrics in r["results"].items():
    print(f"   {target}: MAE={metrics['mae']}, R2={metrics['r2']}")

print()
print("2. SHAP Feature Importance (vitamin_d 예측)")
print("   (영향도가 높은 Feature일수록 비타민D 예측에 중요)")
print()
for item in r["SHAP_feature_importance"]:
    bar = "#" * int(item["importance"] * 3)
    print(f"   {item['feature']:10s} {bar} {item['importance']:.2f}")
