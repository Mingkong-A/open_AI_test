"""
Nutri.Me - 약국 기반 AI 맞춤 영양제 추천 플랫폼
MVP: 룰 기반 + 약사 확인형
"""
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Nutri.Me", page_icon="💊", layout="wide")

# ── 룰 기반 NFS 엔진 ──
def analyze_nutrition(blood, health, lifestyle):
    """
    룰 기반 영양 분석 (의학적 기준선 활용)
    - "결핍/위험" 표현 금지, "기준보다 낮음/높음" 사용
    """
    findings = []
    priorities = []

    # 혈당
    if blood.get("glucose", 0) > 126:
        findings.append(("공복혈당", "기준보다 높음", "red", "의사 상담을 권장합니다", 0))
    elif blood.get("glucose", 0) > 100:
        findings.append(("공복혈당", "기준보다 높음", "orange", "식단 관리와 정기 확인이 필요합니다", 0))

    # 총콜레스테롤
    tc = blood.get("total_cholesterol", 0)
    if tc > 240:
        findings.append(("총콜레스테롤", "기준보다 높음", "red", "의사 상담을 권장합니다", 0))
    elif tc > 200:
        findings.append(("총콜레스테롤", "기준보다 높음", "orange", "식단 관리와 정기 확인이 필요합니다", 0))

    # HDL
    hdl = blood.get("hdl", 0)
    if hdl < 40:
        findings.append(("HDL 콜레스테롤", "기준보다 낮음", "orange", "유산소 운동과 식단 개선이 도움될 수 있습니다", 0))
    elif hdl < 60:
        findings.append(("HDL 콜레스테롤", "기준보다 낮음", "yellow", "적정 범위를 위해 관리가 필요합니다", 0))

    # 중성지방
    tg = blood.get("triglyceride", 0)
    if tg > 200:
        findings.append(("중성지방", "기준보다 높음", "red", "의사 상담을 권장합니다", 0))
    elif tg > 150:
        findings.append(("중성지방", "기준보다 높음", "orange", "식단 관리와 운동이 도움될 수 있습니다", 0))

    # 건강검진 데이터 (비타민D, 철분 등)
    vd = health.get("vitamin_d", 0)
    if vd and vd < 20:
        findings.append(("비타민D", "기준보다 낮음", "orange", "햇빛 노출과 비타민D 보충이 도움될 수 있습니다", 1))
        priorities.append("비타민D")
    elif vd and vd < 30:
        findings.append(("비타민D", "기준보다 낮음", "yellow", "햇빛 노출과 비타민D 보충이 도움될 수 있습니다", 1))
        priorities.append("비타민D")

    iron = health.get("iron", 0)
    if iron and iron < 60:
        findings.append(("철분", "기준보다 낮음", "orange", "철분이 풍부한 음식 섭취가 도움될 수 있습니다", 2))
        priorities.append("철분")

    # 생활습관 기반 영양소 추정
    if lifestyle.get("diet") == "vegan":
        findings.append(("비타민B12", "채식 식단으로 섭취가 부족할 수 있습니다", "yellow", "비타민B12 보충이 도움될 수 있습니다", 3))
        priorities.append("비타민B12")
        findings.append(("철분", "채식 식단으로 섭취가 부족할 수 있습니다", "yellow", "철분 보충이 도움될 수 있습니다", 3))

    if lifestyle.get("stress", 0) > 7:
        findings.append(("마그네슘", "스트레스가 높아 소비가 증가할 수 있습니다", "yellow", "마그네슘 보충이 도움될 수 있습니다", 4))
        priorities.append("마그네슘")

    if lifestyle.get("sleep", 0) < 6:
        findings.append(("비타민B군", "수면 부족 시 도움될 수 있습니다", "yellow", "비타민B 보충이 도움될 수 있습니다", 5))
        priorities.append("비타민B")

    return findings, priorities


# ── 영양제 DB ──
SUPPLEMENTS = [
    {"id": 1, "name": "비타민D 1000IU", "company": "종근당건강", "price": 15000,
     "target": "비타민D", "dose": "1일 1캡슐", "cost_per_day": 500,
     "allergy": ["대두"], "pregnancy": "주의", "upper_limit": "25%"},
    {"id": 2, "name": "비타민D 2000IU", "company": "고려은단", "price": 18000,
     "target": "비타민D", "dose": "1일 1캡슐", "cost_per_day": 600,
     "allergy": [], "pregnancy": "주의", "upper_limit": "50%"},
    {"id": 3, "name": "철분/엽산", "company": "종근당건강", "price": 18000,
     "target": "철분", "dose": "1일 1캡슐", "cost_per_day": 600,
     "allergy": ["유당"], "pregnancy": "적합", "upper_limit": "60%"},
    {"id": 4, "name": "마그네슘 250mg", "company": "솔가", "price": 22000,
     "target": "마그네슘", "dose": "1일 1정", "cost_per_day": 730,
     "allergy": [], "pregnancy": "주의", "upper_limit": "30%"},
    {"id": 5, "name": "비타민B 컴플렉스", "company": "나우푸드", "price": 16000,
     "target": "비타민B", "dose": "1일 1캡슐", "cost_per_day": 530,
     "allergy": [], "pregnancy": "적합", "upper_limit": "안전"},
    {"id": 6, "name": "오메가3 1000mg", "company": "종근당건강", "price": 25000,
     "target": "오메가3", "dose": "1일 2캡슐", "cost_per_day": 1670,
     "allergy": ["어류"], "pregnancy": "적합", "upper_limit": "안전"},
    {"id": 7, "name": "비타민C 1000mg", "company": "고려은단", "price": 9000,
     "target": "비타민C", "dose": "1일 1정", "cost_per_day": 300,
     "allergy": [], "pregnancy": "안전", "upper_limit": "100%"},
]
df = pd.DataFrame(SUPPLEMENTS)

# ── UI ──
st.markdown("""
<style>
.stApp { background: #FFFFFF; }
section[data-testid="stSidebar"] { background: #1a1a2e !important; }
section[data-testid="stSidebar"] * { color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align:center;color:#1a1a1a;'>💊 Nutri.Me</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#666;'>약국 기반 AI 맞춤 영양제 추천 플랫폼 | MVP 시연</p>", unsafe_allow_html=True)

# 사이드바
with st.sidebar:
    st.markdown("### 👤 사용자 정보")
    age = st.selectbox("연령대", ["20대", "30대", "40대", "50대", "60대 이상"], index=2)
    gender = st.selectbox("성별", ["남성", "여성"], index=1)
    height = st.number_input("키 (cm)", 140, 200, 162)
    weight = st.number_input("몸무게 (kg)", 30, 150, 58)
    bmi = round(weight / ((height/100)**2), 1)
    st.caption(f"BMI: {bmi}")

    st.markdown("---")
    st.markdown("### 🩸 약국 혈액 측정")
    st.caption("손가락 채혈, 3~5분 소요")
    glucose = st.slider("공복혈당 (mg/dL)", 60, 300, 108, help="정상: 100 미만, 공복혈당장애: 100~125, 당뇨: 126 이상")
    tc = st.slider("총콜레스테롤 (mg/dL)", 100, 400, 215, help="정상: 200 미만, 경계: 200~239, 높음: 240 이상")
    hdl = st.slider("HDL 콜레스테롤 (mg/dL)", 20, 100, 45, help="정상: 60 이상, 경계: 40~59, 낮음: 40 미만")
    tg = st.slider("중성지방 (mg/dL)", 30, 600, 170, help="정상: 150 미만, 경계: 150~199, 높음: 200 이상")

    st.markdown("---")
    st.markdown("### 🏥 건강검진 데이터")
    st.caption("최근 검진 결과 (선택)")
    vd = st.number_input("비타민D (ng/mL)", 0, 100, 18, help="정상: 30 이상, 부족: 20~30, 결핍: 20 미만")
    iron = st.number_input("철분 (ug/dL)", 10, 200, 55, help="정상: 60~170")

    st.markdown("---")
    st.markdown("### 🧬 생활습관")
    diet = st.selectbox("식단", ["일반식", "채식", "육식 위주", "불규칙"])
    stress = st.slider("스트레스 (1~10)", 1, 10, 7)
    sleep = st.slider("수면 (시간)", 0, 12, 5)
    smoke = st.checkbox("흡연")
    drink = st.checkbox("음주 (주 2회 이상)")

blood = {"glucose": glucose, "total_cholesterol": tc, "hdl": hdl, "triglyceride": tg}
health = {"vitamin_d": vd, "iron": iron}
lifestyle = {"diet": diet, "stress": stress, "sleep": sleep, "smoke": smoke, "drink": drink}

tab1, tab2, tab3 = st.tabs(["📊 AI 분석 리포트", "💊 영양제 추천", "ℹ️ 서비스 소개"])

with tab1:
    st.markdown("### 📊 AI 영양 분석 리포트")
    st.caption("※ 이 리포트는 의학적 진단이 아닙니다. 필요시 의사와 상담하세요.")

    findings, priorities = analyze_nutrition(blood, health, lifestyle)

    # 혈액 수치 요약
    st.markdown("#### 🩸 혈액 수치 분석")
    markers = [
        ("공복혈당", glucose, 100, "(정상: 100 미만)"),
        ("총콜레스테롤", tc, 200, "(정상: 200 미만)"),
        ("HDL", hdl, 60, "(정상: 60 이상)"),
        ("중성지방", tg, 150, "(정상: 150 미만)"),
    ]
    for name, val, threshold, note in markers:
        ok = val <= threshold if name != "HDL" else val >= threshold
        pct = min(val / (threshold * 1.5) * 100, 100) if name != "HDL" else min(val / threshold * 100, 100)
        st.markdown(f"""
        <div style='margin:6px 0;'>
            <div style='display:flex;justify-content:space-between;'>
                <span style='color:#1a1a1a;'><b>{name}</b></span>
                <span style='color:#1a1a1a;'>{val} {note}</span>
            </div>
            <div style='background:#eee;height:10px;border-radius:5px;'>
                <div style='background:#4CAF50;width:{pct if ok else 100-pct}%;height:10px;border-radius:5px;'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if vd > 0:
        vd_pct = min(vd / 30 * 100, 100)
        vd_ok = vd >= 30
        st.markdown(f"""
        <div style='margin:6px 0;'>
            <div style='display:flex;justify-content:space-between;'>
                <span style='color:#1a1a1a;'><b>비타민D</b></span>
                <span style='color:#1a1a1a;'>{vd} (정상: 30 이상)</span>
            </div>
            <div style='background:#eee;height:10px;border-radius:5px;'>
                <div style='background:#4CAF50;width:{vd_pct}%;height:10px;border-radius:5px;'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 🔍 분석 결과")
    if not findings:
        st.success("모든 수치가 기준 범위 내에 있습니다. 현재 건강 상태를 잘 유지하고 계십니다.")
    else:
        for name, status, level, advice, priority in findings:
            icon = {"red": "🔴", "orange": "🟠", "yellow": "🟡"}.get(level, "🟢")
            st.markdown(f"""
            <div style='background:{"#FFF0F0" if level=="red" else "#FFF8E1" if level=="orange" else "#FFFDE7"};padding:10px;border-radius:8px;margin:6px 0;'>
                <b>{icon} {name}</b>: {status}<br>
                <span style='font-size:13px;color:#666;'>{advice}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("#### 💡 약사 확인 사항")
    st.info("위 리포트는 참고용입니다. 약사님과 상담 후 최종 결정해주세요.")
    pharmacist_checked = st.checkbox("약사 확인 완료")
    if pharmacist_checked:
        st.success("✅ 약사 확인 완료. 아래 영양제 추천을 확인하세요.")

with tab2:
    st.markdown("### 💊 맞춤 영양제 추천")
    if not pharmacist_checked:
        st.warning("⚠️ 먼저 위 '약사 확인 완료'를 체크해주세요.")
    else:
        _, priorities = analyze_nutrition(blood, health, lifestyle)

        # 추천 성분 (룰 기반)
        st.markdown("#### 🥇 추천 성분")
        rec_targets = list(dict.fromkeys(priorities))[:3]
        if not rec_targets:
            rec_targets = ["종합비타민"]

        for i, target in enumerate(rec_targets):
            st.markdown(f"**{i+1}. {target}**")

        st.markdown("---")
        st.markdown("#### 🏪 약국 보유 제품")

        for target in rec_targets:
            matches = df[df["target"] == target]
            if not matches.empty:
                st.markdown(f"**{target}**")
                for _, p in matches.iterrows():
                    st.markdown(f"""
                    <div style='border:1px solid #ddd;border-radius:8px;padding:10px;margin:6px 0;background:white;'>
                        <div style='display:flex;justify-content:space-between;'>
                            <span><b>{p['name']}</b> / {p['company']}</span>
                            <span style='color:#1a1a1a;'>{p['price']:,}원 (1일 {p['cost_per_day']:,}원)</span>
                        </div>
                        <div style='font-size:13px;color:#888;'>
                            {p['dose']} | 상한섭취량 대비 {p['upper_limit']}
                            {" | ⚠️ 임산부 주의" if p['pregnancy']=="주의" else ""}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

with tab3:
    st.markdown("### ℹ️ Nutri.Me 서비스 소개")
    st.markdown("""
    #### 핵심: 약국에서 3분 혈액 측정 + AI 분석 → 필요한 영양제만 추천

    **동네 약국에서 이렇게 이용하세요:**

    1. **약국 방문** → 손가락 한 방울로 혈당/콜레스테롤 측정 (3분)
    2. **건강검진 결과** → 작년 검진 수치를 입력하거나 연동
    3. **생활습관 문진** → 식단/스트레스/수면 정보 입력
    4. **AI 분석** → 기준 대비 내 수치 + 필요한 영양소 추천
    5. **약사 확인** → 약사가 리포트 확인 후 최종 추천
    6. **제품 선택** → 약국 보유 제품 중에서 선택

    #### 차별점

    | 구분 | 기존 | Nutri.Me |
    |------|------|---------|
    | 건강검진 앱 | 결과만 보여줌 | + 영양제 추천 |
    | 영양제 구독 | 문진만 | + 실제 혈액 데이터 |
    | 약사 상담 | 주관적 | + 데이터 객관성 |
    | 병원 검사 | 비용 ↑ 시간 ↑ | 저렴하고 빠름 |

    #### AI 학습 전략

    - **MVP**: 의학적 기준선 기반 룰 엔진
    - **v2**: KNHANES(국민건강영양조사) 공개 데이터로 XGBoost 사전학습
    - **v3**: 실제 사용자 데이터로 고도화

    ---
    <div style='text-align:center;color:#888;font-size:12px;'>
    Nutri.Me | AI Bootcamp Project 2026 | 본 데모는 MVP v1(룰 기반)입니다.
    </div>
    """, unsafe_allow_html=True)
