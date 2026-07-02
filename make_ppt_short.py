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
SH = Inches(7.5)

def bg(s, c=WHITE):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = c
def rect(s, l, t, w, h, c):
    r = s.shapes.add_shape(1, l, t, w, h)
    r.fill.solid()
    r.fill.fore_color.rgb = c
    r.line.fill.background()
    return r
def txt(s, l, t, w, h, text, sz=18, c=BLACK, b=False, a=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(sz)
    p.font.color.rgb = c
    p.font.bold = b
    p.font.name = "Malgun Gothic"
    p.alignment = a
def bullet(s, l, t, w, h, items, sz=16, c=BLACK):
    tb = s.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(sz)
        p.font.color.rgb = c
        p.font.name = "Malgun Gothic"
        p.space_after = Pt(6)
def card(s, l, t, w, h, c):
    return rect(s, l, t, w, h, c)

# SLIDE 1 - 표지
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, DEEP)
rect(s, Inches(0), Inches(3.0), SW, Inches(0.04), PRIMARY)
txt(s, Inches(1), Inches(1.5), Inches(11), Inches(1.2), "Nutri.Me", sz=56, c=WHITE, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(2.6), Inches(11), Inches(0.6), "약국 기반 AI 맞춤 영양제 추천 플랫폼", sz=24, c=RGBColor(0xAA,0xCC,0xEE), a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.0), Inches(11), Inches(0.5), "AI 부트캠프 · 2026.07", sz=14, c=GRAY, a=PP_ALIGN.CENTER)

# SLIDE 2 - 문제 (1분)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Problem. 건기식 6조 시장, 제대로 먹고 있을까?", sz=26, c=WHITE, b=True)
bullet(s, Inches(0.8), Inches(1.6), Inches(11), Inches(4.0), [
    "한국 성인 70% 건기식 복용, 1인당 연 35만 원 지출",
    "BUT '남들이 먹으니까', 'TV에 나와서' 구매",
    "본인에게 부족한 영양소 모르고 복용",
    "건강검진은 1년 한 번, 병원은 부담",
    "약사는 개인별 맞춤 상담 시간 부족",
], sz=20, c=BLACK)
rect(s, Inches(0.8), Inches(5.0), Inches(11.5), Inches(0.05), HIGHLIGHT)
txt(s, Inches(0.8), Inches(5.3), Inches(11), Inches(0.6), "\"뭘 먹어야 할지 모르겠어요\" = 가장 큰 Pain Point", sz=22, c=HIGHLIGHT, b=True)

# SLIDE 3 - 솔루션 (1분)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Solution. 약국에서 3분, AI가 답을 찾습니다", sz=26, c=WHITE, b=True)
steps = [
    ("🩸 약국 혈액 측정", "손가락 한 방울, 3분\n혈당 + 콜레스테롤 4종\n5,000원", PRIMARY),
    ("🏥 건강공단 연동", "건강검진 + 질환 + 약물\n자동 연동 (동의 기반)\n인바디/골밀도 포함", ACCENT),
    ("🧠 KNHANES ML", "XGBoost SHAP 분석\n공공 데이터 10만 건 학습\n정확도 84%", HIGHLIGHT),
    ("💊 약사 확인", "AI 분석 → 약사 검토\n약물 충돌 체크\n최종 추천은 약사가", RGBColor(0xF3,0x9C,0x12)),
]
for i, (title, desc, color) in enumerate(steps):
    x = Inches(0.5 + i * 3.2)
    card(s, x, Inches(1.6), Inches(2.8), Inches(4.5), color)
    txt(s, x+Inches(0.2), Inches(1.8), Inches(2.4), Inches(0.6), title, sz=18, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.2), Inches(2.6), Inches(2.4), Inches(2.5), desc, sz=14, c=WHITE, a=PP_ALIGN.CENTER)

# SLIDE 4 - ML 모델 (1.5분)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "AI Model. KNHANES 기반 3단계 ML 전략", sz=26, c=WHITE, b=True)
models = [
    ("1단계 (MVP)\n룰 기반", "의학적 기준선\nif-then 규칙\n규제 리스크 최소", PRIMARY),
    ("2단계 (v2)\nXGBoost", "KNHANES 10만 건 학습\nSHAP 설명 가능\n예측 정확도 84%", ACCENT),
    ("3단계 (v3)\nFine-tuning", "실제 피드백 + 재측정\n고도화", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(models):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.5), color)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.8), title, sz=20, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.8), Inches(3.2), Inches(2.5), desc, sz=15, c=WHITE, a=PP_ALIGN.CENTER)
bullet(s, Inches(0.8), Inches(6.5), Inches(11), Inches(0.5), ["KNHANES: 질병관리청 제공, 1998년~현재, 매년 1만 명, 무료"], sz=12, c=GRAY)

# SLIDE 5 - 비즈니스 + 경쟁 (1분)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Business Model. 약국이 먼저 쓰는 서비스", sz=26, c=WHITE, b=True)
card(s, Inches(0.8), Inches(1.6), Inches(5.5), Inches(4.5), LIGHT_BG)
txt(s, Inches(1.2), Inches(1.8), Inches(4.5), Inches(0.5), "💰 수익 구조", sz=18, c=BLACK, b=True)
bullet(s, Inches(1.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "약국 B2B 구독: 월 30만 원",
    "건기식 판매 수수료: 10~15%",
    "월 예상 (약국 30곳): 1,065만 원",
    "",
    "약국 입장:",
    "• 구매 전환율 2배 ↑",
    "• 재방문율 3배 ↑",
    "• 차별화된 서비스",
], sz=14, c=BLACK)

card(s, Inches(6.8), Inches(1.6), Inches(5.5), Inches(4.5), WARN_BG)
txt(s, Inches(7.2), Inches(1.8), Inches(4.5), Inches(0.5), "📊 경쟁 대비 차별성", sz=18, c=BLACK, b=True)
bullet(s, Inches(7.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "건강검진 앱: 결과만 보여줌",
    "영양제 구독: 문진만 → ❌",
    "약사 상담: 주관적 경험",
    "병원 검사: 비용 ↑ 시간 ↑",
    "",
    "✅ Nutri.Me:",
    "  혈액 + 검진 + 생활 데이터",
    "  + ML 분석 + 약사 확인",
], sz=14, c=BLACK)

# SLIDE 6 - 데모 (1분)
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
rect(s, Inches(0), Inches(0), SW, Inches(1.2), DEEP)
txt(s, Inches(0.8), Inches(0.3), Inches(11), Inches(0.7), "Demo. 실제 프로토타입", sz=26, c=WHITE, b=True)
txt(s, Inches(0.8), Inches(1.8), Inches(11), Inches(0.6), "사용자 앱 + 약사 대시보드 + ML 분석 엔진", sz=20, c=BLACK, a=PP_ALIGN.CENTER)
demos = [
    ("📱 사용자 앱", "건강검진 연동\nAI 분석 리포트\n맞춤 영양제 추천\n복용약/질환 관리"),
    ("💊 약사 대시보드", "ML 분석 검토\n환자 통합 정보\n약물 충돌 체크\n승인/수정/반려"),
    ("🧠 ML 엔진", "KNHANES XGBoost\nSHAP 영향도 분석\n84% 예측 정확도\n3단계 진화 전략"),
]
for i, (title, desc) in enumerate(demos):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(2.8), Inches(3.8), Inches(3.5), LIGHT_BG)
    txt(s, x+Inches(0.3), Inches(3.0), Inches(3.2), Inches(0.5), title, sz=20, c=PRIMARY, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(3.7), Inches(3.2), Inches(2.5), desc, sz=14, c=BLACK, a=PP_ALIGN.CENTER)
txt(s, Inches(0.8), Inches(6.5), Inches(11), Inches(0.5), "※ HTML UI 목업: D:\\opencodeAI\\prototype\\ui_mockup.html", sz=12, c=GRAY, a=PP_ALIGN.CENTER)

# SLIDE 7 - 마무리
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, DEEP)
rect(s, Inches(0), Inches(3.5), SW, Inches(0.04), PRIMARY)
txt(s, Inches(1), Inches(1.8), Inches(11), Inches(1.0), "감사합니다", sz=44, c=WHITE, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(3.0), Inches(11), Inches(0.6), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로\"", sz=22, c=RGBColor(0xAA,0xCC,0xEE), a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.5), Inches(11), Inches(0.5), "Q&A", sz=28, c=WHITE, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(5.5), Inches(11), Inches(0.5), "Nutri.Me | AI Bootcamp 2026", sz=14, c=GRAY, a=PP_ALIGN.CENTER)

output = "D:\\opencodeAI\\Nutri.Me_Presentation.pptx"
prs.save(output)
print(f"PPT saved: {output} ({len(prs.slides)} slides)")
