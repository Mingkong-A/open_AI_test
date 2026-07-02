"""Nutri.Me AI 예측 데모 — 실제 모델로 사용자 예측 + SHAP 설명"""
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
import joblib
import json
import pathlib

model_dir = pathlib.Path(__file__).parent / "models"

# 1. 모델 로드
models = {}
for t in ["vitamin_d", "iron"]:
    models[t] = joblib.load(str(model_dir / f"xgb_{t}.pkl"))
explainer = shap.TreeExplainer(models["vitamin_d"])

features = ["age", "gender", "bmi", "smoking", "stress", "sleep", "indoor", "exercise"]

# 2. 테스트 사용자 3명
users = pd.DataFrame([
    # [age, gender, bmi, smoking, stress, sleep, indoor, exercise]
    # 여성 45세, 실내근무, 운동 부족
    [45, 1, 24.5, 0, 8, 5.5, 10, 0],
    # 남성 35세, 활동적, 운동 많음
    [35, 0, 22.0, 1, 4, 7.5, 4, 2],
    # 남성 60세, 비만, 흡연, 실내활동 많음
    [60, 0, 29.0, 1, 6, 6.0, 12, 1],
], columns=features)

user_names = ["이정은 (45세·여성·사무직)", "김민수 (35세·남성·활동적)", "박영호 (60세·남성·고위험)"]

import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
print("=" * 68)
print("  Nutri.Me AI 예측 데모 - KNHANES 기반 XGBoost + SHAP")
print("=" * 68)

for i, user in users.iterrows():
    X = user.values.reshape(1, -1)
    
    print(f"\n{'─' * 68}")
    print(f"  📋 사용자: {user_names[i]}")
    print(f"{'─' * 68}")
    print(f"  입력: 나이={int(user.age)}세 | 성별={'여' if user.gender else '남'} | BMI={user.bmi}")
    print(f"        흡연={'⭕' if user.smoking else '❌'} | 스트레스={int(user.stress)}/10 | 수면={user.sleep}h")
    print(f"        실내활동={int(user.indoor)}h/일 | 운동={'안함' if user.exercise==0 else '주1~2' if user.exercise==1 else '주3+'}")
    
    print(f"\n  📊 예측 결과:")
    for t_name, t_label in [("vitamin_d", "비타민 D"), ("iron", "철분(페리틴)")]:
        pred = models[t_name].predict(X)[0]
        if t_name == "vitamin_d":
            status = "부족 ❌" if pred < 20 else ("충분 ✅" if pred >= 30 else "경계 ⚠️")
            unit = "ng/mL"
        else:
            status = "부족 ❌" if pred < 30 else ("충분 ✅" if pred >= 60 else "경계 ⚠️")
            unit = "ug/dL"
        print(f"    {t_label:12s}: {pred:.1f} {unit:8s} → {status}")
    
    # 3. SHAP 설명 (비타민D 기준)
    sv = explainer.shap_values(X)[0]
    shap_df = pd.DataFrame({"feature": features, "impact": sv}).sort_values("impact", key=abs, ascending=False)
    
    print(f"\n  🔍 SHAP 분석 — 비타민D 예측에 영향을 미친 요인:")
    for _, r in shap_df.iterrows():
        direction = "⬆️ 상승" if r.impact > 0 else "⬇️ 하락"
        bar_len = int(abs(r.impact) / shap_df["impact"].abs().max() * 20)
        bar = "█" * bar_len
        print(f"    {r.feature:10s} {bar:22s} {r.impact:+.2f} ({direction})")
    
    # 요약 문장
    top_feature = shap_df.iloc[0]
    direction_kr = "높게" if top_feature.impact > 0 else "낮게"
    print(f"\n  💬 AI 해설: \"{user_names[i].split('(')[0].strip()}님의 비타민D 예측에")
    print(f"     '{top_feature.feature}' 항목이 가장 큰 영향을 미쳤습니다")
    print(f"     (SHAP 값 {top_feature.impact:+.2f}, 예측을 {direction_kr} 만드는 요인).\"")

print(f"\n{'=' * 68}")
print("  ✅ 데모 완료 - 실제 XGBoost 모델 + SHAP 기반 예측")
print(f"{'=' * 68}")
