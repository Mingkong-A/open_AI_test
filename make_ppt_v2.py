from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x66, 0x66, 0x66)
PRIMARY = RGBColor(0x4A, 0x90, 0xD9)
ACCENT = RGBColor(0x5C, 0xC4, 0xA0)
HIGHLIGHT = RGBColor(0xFF, 0x6B, 0x6B)
LIGHT_BG = RGBColor(0xE8, 0xF4, 0xFD)
WARN_BG = RGBColor(0xFF, 0xF3, 0xE0)
DEEP = RGBColor(0x1A, 0x1A, 0x2E)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW = Inches(13.333)

def bg(s, c=WHITE):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = c
def rect(s, l, t, w, h, c):
    r = s.shapes.add_shape(1, l, t, w, h)
    r.fill.solid(); r.fill.fore_color.rgb = c; r.line.fill.background()
def txt(s, l, t, w, h, text, sz=18, c=BLACK, b=False, a=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.size = Pt(sz); p.font.color.rgb = c; p.font.bold = b
    p.font.name = "Malgun Gothic"; p.alignment = a
def bullet(s, l, t, w, h, items, sz=16, c=BLACK):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item; p.font.size = Pt(sz); p.font.color.rgb = c
        p.font.name = "Malgun Gothic"; p.space_after = Pt(6)
def card(s, l, t, w, h, c):
    return rect(s, l, t, w, h, c)

# S1: 서비스 개요
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, DEEP)
rect(s, Inches(0), Inches(3.2), SW, Inches(0.04), PRIMARY)
txt(s, Inches(1), Inches(1.5), Inches(11), Inches(1.2), "Nutri.Me", sz=56, c=WHITE, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(2.6), Inches(11), Inches(0.6), "약국 기반 AI 맞춤 영양제 추천 플랫폼", sz=24, c=RGBColor(0xAA,0xCC,0xEE), a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(3.8), Inches(11), Inches(0.8), "약국 혈액 측정 + 건강검진 연동 + KNHANES ML 분석", sz=16, c=GRAY, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.6), Inches(11), Inches(0.5), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로\"", sz=18, c=RGBColor(0xFF,0xCC,0x80), b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(5.8), Inches(11), Inches(0.4), "AI Bootcamp 2026", sz=14, c=GRAY, a=PP_ALIGN.CENTER)

# S2: 사용자 정의
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Target. 누구를 위한 서비스인가?", sz=26, c=WHITE, b=True)

card(s, Inches(0.8), Inches(1.6), Inches(3.5), Inches(5.0), RGBColor(0xFF,0xF3,0xE0))
txt(s, Inches(1.1), Inches(1.8), Inches(3.0), Inches(0.5), "👤 사용자 (B2C)", sz=20, c=BLACK, b=True)
bullet(s, Inches(1.1), Inches(2.4), Inches(3.0), Inches(3.5), [
    "40~60대 건강검진 이상자",
    "영양제 고민하는 20~30대",
    "\"뭘 먹어야 할지 모르겠어\"",
    "5,000원에 혈액 측정",
    "무료 앱 + 선택 리포트",
], sz=14, c=BLACK)

card(s, Inches(4.8), Inches(1.6), Inches(3.5), Inches(5.0), RGBColor(0xE8,0xF5,0xE9))
txt(s, Inches(5.1), Inches(1.8), Inches(3.0), Inches(0.5), "💊 약국 (B2B)", sz=20, c=BLACK, b=True)
bullet(s, Inches(5.1), Inches(2.4), Inches(3.0), Inches(3.5), [
    "동네 약국, 프랜차이즈",
    "AI 분석으로 차별화",
    "구매 전환율 2배 ↑",
    "재방문율 3배 ↑",
    "월 30만 원 구독",
], sz=14, c=BLACK)

card(s, Inches(8.8), Inches(1.6), Inches(3.5), Inches(5.0), RGBColor(0xE3,0xF2,0xFD))
txt(s, Inches(9.1), Inches(1.8), Inches(3.0), Inches(0.5), "🏥 기관 연계", sz=20, c=BLACK, b=True)
bullet(s, Inches(9.1), Inches(2.4), Inches(3.0), Inches(3.5), [
    "건강보험공단 API",
    "건강검진 센터 연계",
    "약물-영양제 충돌 DB",
    "KNHANES 공공 데이터",
    "인바디/골밀도 연동",
], sz=14, c=BLACK)

# S3: 문제 정의
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Problem. 건기식 6조 시장의 문제", sz=26, c=WHITE, b=True)
bullet(s, Inches(0.8), Inches(1.6), Inches(11), Inches(2.5), [
    "한국 성인 70% 건기식 복용, 1인당 연 35만 원 지출",
    "BUT '남들이 먹으니까', 'TV에 나와서' 구매 (본인에게 필요한지 모름)",
    "건강검진은 1년에 한 번, 병원은 부담스러움",
    "약사는 개인별 맞춤 상담 시간 부족",
], sz=20, c=BLACK)
rect(s, Inches(0.8), Inches(4.5), Inches(11.5), Inches(0.05), HIGHLIGHT)
txt(s, Inches(0.8), Inches(4.8), Inches(11), Inches(0.6), "\"뭘 먹어야 할지 모르겠어요\" = Pain Point", sz=22, c=HIGHLIGHT, b=True)
card(s, Inches(0.8), Inches(5.6), Inches(11.5), Inches(1.2), LIGHT_BG)
bullet(s, Inches(1.2), Inches(5.8), Inches(10.5), Inches(1.0), [
    "기존: 문진 or TV 광고 or 주변 추천 → 맹목적 구매",
    "Nutri.Me: 혈액 측정 + 건강검진 + AI 분석 → 객관적 추천",
], sz=16, c=BLACK)

# S4: PHR 데이터 활용
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Data. PHR 데이터 활용", sz=26, c=WHITE, b=True)
data = [
    ("🩸 약국 혈액 측정", "공복혈당, 총콜레스테롤\nHDL, 중성지방", "3분, 5,000원", "필수"),
    ("🏥 건강검진 연동", "비타민D, 철분, 간수치\n골밀도 T-score", "건강공단 API", "필수"),
    ("⚖️ 인바디 연동", "체지방률, 골격근량\n기초대사량", "약국/헬스장", "선택"),
    ("💊 복용 약물/질환", "현재 복용 약물\n보유 질환 정보", "사용자 입력", "필수"),
    ("🧬 생활습관", "식단, 스트레스, 수면\n흡연, 음주", "Apple Health", "선택"),
]
for i, (title, desc, src, req) in enumerate(data):
    y = Inches(1.5 + i * 1.05)
    bg_c = LIGHT_BG if i % 2 == 0 else WHITE
    card(s, Inches(0.8), y, Inches(11.5), Inches(0.9), bg_c)
    txt(s, Inches(1.0), y+Inches(0.1), Inches(2.5), Inches(0.6), title, sz=15, c=BLACK, b=True)
    txt(s, Inches(3.6), y+Inches(0.1), Inches(4.0), Inches(0.6), desc, sz=13, c=GRAY)
    txt(s, Inches(7.8), y+Inches(0.1), Inches(2.5), Inches(0.6), src, sz=12, c=PRIMARY)
    txt(s, Inches(10.5), y+Inches(0.1), Inches(1.5), Inches(0.6), req, sz=12, c=ACCENT, b=True)
txt(s, Inches(0.8), Inches(6.8), Inches(11), Inches(0.5), "※ 모든 데이터는 사용자 동의 기반 · 건강보험공단 API 또는 사용자 직접 입력", sz=11, c=GRAY)

# S5: AI 기술 활용
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "AI Model. KNHANES 기반 ML 학습 전략", sz=26, c=WHITE, b=True)
models = [
    ("1단계 (MVP)\n룰 기반 시스템", "의학적 기준선\nif-then 규칙\n규제 리스크 최소", PRIMARY),
    ("2단계 (v2)\nXGBoost", "KNHANES 10만 건 학습\nSHAP 설명 가능\n예측 정확도 84%", ACCENT),
    ("3단계 (v3)\nFine-tuning", "실제 피드백 +\n재측정 데이터로 고도화", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(models):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.0), color)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.8), title, sz=20, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.8), Inches(3.2), Inches(2.5), desc, sz=15, c=WHITE, a=PP_ALIGN.CENTER)
bullet(s, Inches(0.8), Inches(6.0), Inches(11), Inches(1.2), [
    "KNHANES: 질병관리청 제공, 1998년~현재, 매년 1만 명, 무료 다운로드, 1,000+ 논문 활용",
    "ML로 혈중 비타민D/철분/콜레스테롤 예측 → 개인 맞춤 영양제 추천",
], sz=13, c=GRAY)

# S6: 서비스 구조도
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Flow. 서비스 구조도", sz=26, c=WHITE, b=True)
steps = [
    ("1. 혈액 측정", "약국 3분\n5,000원", PRIMARY),
    ("2. 건강공단", "검진+질환+약물\n자동 연동", ACCENT),
    ("3. ML 분석", "KNHANES\nXGBoost SHAP", HIGHLIGHT),
    ("4. 약사 확인", "검토/승인/수정\n책임 소재", RGBColor(0xF3,0x9C,0x12)),
    ("5. 사용자", "리포트+추천\n약국 구매", ACCENT),
]
for i, (title, desc, color) in enumerate(steps):
    x = Inches(0.3 + i * 2.6)
    card(s, x, Inches(1.6), Inches(2.3), Inches(3.5), color)
    txt(s, x+Inches(0.2), Inches(1.8), Inches(1.9), Inches(0.5), title, sz=16, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.2), Inches(2.5), Inches(1.9), Inches(2.0), desc, sz=13, c=WHITE, a=PP_ALIGN.CENTER)
data_flow = [
    ("📥 입력 데이터", "🤖 AI 분석 엔진", "📤 출력 결과"),
    ("혈액 4종 + 검진 6종\n복용약/질환/알레르기\n생활습관 5종",
     "KNHANES XGBoost\nSHAP 영향도 분석\n약물 충돌 체크\n84% 예측 정확도",
     "성분별 부족량 분석\n1일 권장 용량\n예상 정상 도달 기간\n약사 확인 리포트"),
]
card(s, Inches(0.8), Inches(5.5), Inches(11.5), Inches(1.5), LIGHT_BG)
for j, h in enumerate(["📥 입력 데이터", "🤖 AI 분석 엔진", "📤 출력 결과"]):
    txt(s, Inches(1.0 + j * 3.8), Inches(5.6), Inches(3.5), Inches(0.4), h, sz=14, c=BLACK, b=True)
for j, d in enumerate(["혈액 4종 + 검진 6종\n복용약/질환/알레르기\n생활습관 5종", "KNHANES XGBoost\nSHAP 영향도 분석\n약물 충돌 체크\n84% 예측 정확도", "성분별 부족량 분석\n1일 권장 용량\n예상 정상 도달 기간\n약사 확인 리포트"]):
    txt(s, Inches(1.0 + j * 3.8), Inches(6.0), Inches(3.5), Inches(1.0), d, sz=12, c=GRAY)

# S7: 주요화면
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "UI. 주요 화면 구성", sz=26, c=WHITE, b=True)
screens = [
    ("📱 사용자 앱", "홈 대시보드\n건강검진 결과\nAI 분석 리포트\n맞춤 영양제 추천\nMY/복용약 관리"),
    ("💊 약사 대시보드", "대기 분석 목록\nML 리포트 검토\n환자 통합 정보\n약물 충돌 체크\n승인/수정/반려"),
    ("🧠 ML 분석 화면", "SHAP 영향도 (%)\n성분별 부족량\n권장 용량/기간\n예측 정확도\n약사 코멘트"),
]
for i, (title, desc) in enumerate(screens):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.5), LIGHT_BG)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.5), title, sz=20, c=PRIMARY, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.5), Inches(3.2), Inches(3.0), desc, sz=14, c=BLACK, a=PP_ALIGN.CENTER)
txt(s, Inches(0.8), Inches(6.5), Inches(11), Inches(0.5), "※ HTML UI 목업: D:\\opencodeAI\\prototype\\ui_mockup.html (더블클릭 실행)", sz=12, c=GRAY, a=PP_ALIGN.CENTER)

# S8: 차별성
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Differentiation. 경쟁사 대비 차별점", sz=26, c=WHITE, b=True)
headers = ["", "건강검진 앱", "영양제 구독", "약사 상담", "병원 검사", "Nutri.Me"]
rows = [
    ["혈액 데이터",    "❌", "❌", "❌", "✅", "✅ (약국 측정)"],
    ["생활 데이터",    "❌", "✅", "✅", "❌", "✅"],
    ["건강검진 연동",  "✅", "❌", "❌", "✅", "✅ (API)"],
    ["비용",          "무료", "3만 원", "무료", "10만↑", "5천 원"],
    ["시간",          "10분", "5분", "10분", "2시간↑", "10분"],
    ["약국 구매",     "❌", "❌", "✅", "❌", "✅"],
]
for j, h in enumerate(headers):
    x = Inches(0.3 + j * 2.1)
    card(s, x, Inches(1.5), Inches(1.9), Inches(0.7), PRIMARY)
    txt(s, x, Inches(1.55), Inches(1.9), Inches(0.6), h, sz=13, c=WHITE, b=True, a=PP_ALIGN.CENTER)
for i, row in enumerate(rows):
    y = Inches(2.3 + i * 0.75)
    bg_c = LIGHT_BG if i % 2 == 0 else WHITE
    for j, cell in enumerate(row):
        x = Inches(0.3 + j * 2.1)
        card(s, x, y, Inches(1.9), Inches(0.65), bg_c)
        is_me = (j == 5)
        txt(s, x, y+Inches(0.08), Inches(1.9), Inches(0.5), cell, sz=13, c=PRIMARY if is_me else BLACK, b=is_me, a=PP_ALIGN.CENTER)
txt(s, Inches(0.3), Inches(6.8), Inches(11), Inches(0.5), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로\"", sz=16, c=HIGHLIGHT, b=True, a=PP_ALIGN.CENTER)

# S9: 사업모델
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Business Model. 수익 구조 및 확장", sz=26, c=WHITE, b=True)
card(s, Inches(0.8), Inches(1.6), Inches(5.5), Inches(5.0), LIGHT_BG)
txt(s, Inches(1.2), Inches(1.8), Inches(4.5), Inches(0.5), "💰 수익 모델", sz=20, c=BLACK, b=True)
bullet(s, Inches(1.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "1. 약국 B2B 구독: 월 30만 원",
    "  (측정기 + AI 시스템 포함)",
    "2. 건기식 판매 수수료 10~15%",
    "3. 사용자 프리미엄: 월 3,900원",
    "",
    "월 예상 매출 (약국 30곳 기준):",
    "  B2B: 900만 원",
    "  수수료: 165만 원",
    "  합계: 약 1,065만 원",
], sz=14, c=BLACK)

card(s, Inches(6.8), Inches(1.6), Inches(5.5), Inches(5.0), WARN_BG)
txt(s, Inches(7.2), Inches(1.8), Inches(4.5), Inches(0.5), "📈 확장 계획", sz=20, c=BLACK, b=True)
bullet(s, Inches(7.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "MVP: 약국 10곳 + 혈액 4종",
    "v2: 약국 30곳 + KNHANES ML",
    "v3: 약국 100곳 + Apple Health",
    "",
    "약국 혜택:",
    "• 구매 전환율 2배 ↑",
    "• 재방문율 3배 ↑",
    "• 인근 약국 대비 차별화",
    "• AI 분석 기반 신뢰도 ↑",
], sz=14, c=BLACK)

# S10: 기대효과
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Expectation. 기대 효과", sz=26, c=WHITE, b=True)

eff = [
    ("👤 사용자", "건강검진 + 혈액 데이터 기반\n정확한 영양제 추천\n불필요한 영양제 비용 절감", PRIMARY),
    ("💊 약국", "차별화된 서비스로 경쟁력\n매출 35% 증가 경험\n고객 충성도 향상", ACCENT),
    ("🏥 사회", "맞춤 건기식 복용으로\n건강 개선 기대\n의료비 절감 효과", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(eff):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.0), color)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.5), title, sz=22, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.5), Inches(3.2), Inches(2.5), desc, sz=15, c=WHITE, a=PP_ALIGN.CENTER)

card(s, Inches(0.8), Inches(6.0), Inches(11.5), Inches(1.0), LIGHT_BG)
txt(s, Inches(1.2), Inches(6.2), Inches(10.5), Inches(0.5), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로\" 질문 있으시면 받겠습니다.", sz=18, c=PRIMARY, b=True, a=PP_ALIGN.CENTER)

output = "D:\\opencodeAI\\Nutri.Me_Presentation.pptx"
prs.save(output)
print(f"PPT saved: {output} ({len(prs.slides)} slides)")
