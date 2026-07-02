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

def header(s, text):
    rect(s, Inches(0), Inches(0), SW, Inches(1.2), PRIMARY)
    txt(s, Inches(0.8), Inches(0.25), Inches(11), Inches(0.8), text, sz=28, c=WHITE, b=True)

def footer(s):
    txt(s, Inches(0.5), Inches(6.8), Inches(5), Inches(0.5), "Nutri.Me Project", sz=10, c=GRAY)

def card(s, l, t, w, h, c):
    return rect(s, l, t, w, h, c)

# ── SLIDE 1 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, PRIMARY)
txt(s, Inches(1), Inches(2.0), Inches(11), Inches(1.2), "Nutri.Me", sz=60, c=WHITE, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(3.2), Inches(11), Inches(0.8), "약국 기반 AI 맞춤 영양제 추천 플랫폼", sz=28, c=WHITE, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.5), Inches(11), Inches(0.5), "AI 부트캠프 최종 프로젝트 | 2026.07", sz=16, c=RGBColor(0xCC,0xDD,0xFF), a=PP_ALIGN.CENTER)

# ── SLIDE 2 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Problem. 한국인 건기식, 제대로 먹고 있을까?")
bullet(s, Inches(0.8), Inches(1.6), Inches(11), Inches(2.0), [
    "한국 성인 70% 이상 건강기능식품 복용, 1인당 연 35만 원 지출",
    "하지만 대부분 '남들이 먹으니까', 'TV에 나와서' 구매",
    "본인에게 진짜 부족한 영양소를 모르고 복용",
    "병원은 부담스럽고, 건강검진은 1년에 한 번",
    "약국은 가깝지만 맞춤 상담 받기 어려움",
], sz=18, c=BLACK)
rect(s, Inches(0.8), Inches(4.5), Inches(11.5), Inches(0.05), HIGHLIGHT)
txt(s, Inches(0.8), Inches(4.8), Inches(11), Inches(0.6), "\"뭘 먹어야 할지 모르겠어요\" = 6조 시장의 가장 큰 Pain Point", sz=20, c=HIGHLIGHT, b=True)
footer(s)

# ── SLIDE 3 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Solution. 약국에서 3분이면 답이 나옵니다")
steps = [
    ("1. 혈액 측정", "약국에서 3분\n혈당 + 지질 4종\n(손가락 채혈)", PRIMARY),
    ("2. 데이터 결합", "건강검진 + 생활습관\n+ 증상 설문\nApple Health(예정)", ACCENT),
    ("3. AI 분석", "룰 기반 NFS\n→ KNHANES XGBoost\n→ Fine-tuning", HIGHLIGHT),
    ("4. 약사 확인", "약사가 리포트 확인\n→ 성분 추천\n→ 제품 선택", RGBColor(0xF3,0x9C,0x12)),
]
for i, (title, desc, color) in enumerate(steps):
    x = Inches(0.5 + i * 3.2)
    card(s, x, Inches(1.8), Inches(2.8), Inches(4.0), color)
    txt(s, x+Inches(0.2), Inches(2.0), Inches(2.4), Inches(0.5), title, sz=22, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.2), Inches(2.8), Inches(2.4), Inches(2.0), desc, sz=15, c=WHITE, a=PP_ALIGN.CENTER)
txt(s, Inches(0.8), Inches(6.2), Inches(11), Inches(0.5), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로 구매\"", sz=18, c=BLACK, b=True, a=PP_ALIGN.CENTER)
footer(s)

# ── SLIDE 4 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Data. 어떤 데이터로 분석할까?")
card(s, Inches(0.8), Inches(1.6), Inches(11.5), Inches(4.5), LIGHT_BG)
data_items = [
    ("🩸 약국 혈액 측정", "공복혈당, 총콜레스테롤, HDL, 중성지방 (3분)", "필수", "#4CAF50"),
    ("🏥 건강검진 이력", "비타민D, 철분, 간수치 등 (작년 검진 결과)", "필수", "#4CAF50"),
    ("💊 복용 약물/영양제", "현재 복용 중인 약물과 중복 확인", "필수", "#4CAF50"),
    ("🧬 생활습관 문진", "식단, 스트레스, 수면, 흡연, 음주", "선택", "#FF9800"),
    ("📱 Apple Health PHR", "수면/HRV/활동량 (v2부터)", "v2", "#888"),
]
for i, (item, desc, req, color) in enumerate(data_items):
    y = Inches(1.8 + i * 0.85)
    txt(s, Inches(1.2), y, Inches(2.5), Inches(0.6), item, sz=16, c=BLACK, b=True)
    txt(s, Inches(3.8), y, Inches(6.5), Inches(0.6), desc, sz=14, c=GRAY)
    txt(s, Inches(10.5), y, Inches(1.5), Inches(0.6), req, sz=13, c=RGBColor(0x4C,0xAF,0x50) if "필수" in req else GRAY, b=True)
footer(s)

# ── SLIDE 5 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "AI Model. 3단계 진화 전략")
models = [
    ("1단계 (MVP)\n룰 기반 시스템", "의학적 기준선 기반\nif-then 규칙\n개발 1주\n설명 용이 / 규제 리스크 최소", PRIMARY),
    ("2단계 (v2)\nKNHANES XGBoost", "국민건강영양조사\n每年 1만 명, 20년치\n공개 데이터로 사전학습\nFeature Importance + SHAP", ACCENT),
    ("3단계 (v3)\nFine-tuning", "실제 사용자 피드백 +\n재측정 데이터로 고도화\n3개월 전 예측 vs 실제", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(models):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.8), color)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.7), title, sz=20, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.8), Inches(3.2), Inches(3.0), desc, sz=14, c=WHITE, a=PP_ALIGN.CENTER)
bullet(s, Inches(0.8), Inches(6.8), Inches(11), Inches(0.5), [
    "참고: KNHANES는 질병관리청 제공, 무료 다운로드 가능, 1,000+ 편 논문에서 활용"
], sz=11, c=GRAY)

# ── SLIDE 6 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Safety. 안전장치")
card(s, Inches(0.8), Inches(1.6), Inches(5.5), Inches(4.5), WARN_BG)
txt(s, Inches(1.2), Inches(1.8), Inches(4.5), Inches(0.5), "금지 표현 (절대 사용 금지)", sz=18, c=HIGHLIGHT, b=True)
bullet(s, Inches(1.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "\"비타민D 결핍입니다\"",
    "\"빈혈 위험이 있습니다\"",
    "\"당뇨 치료가 필요합니다\"",
    "\"이걸 먹으면 낫습니다\"",
    "\"OO 질환에 좋습니다\"",
    "",
    "→ 모두 의료법/약사법 위반 가능성",
], sz=14, c=BLACK)

card(s, Inches(6.8), Inches(1.6), Inches(5.5), Inches(4.5), LIGHT_BG)
txt(s, Inches(7.2), Inches(1.8), Inches(4.5), Inches(0.5), "안전한 대체 표현", sz=18, c=PRIMARY, b=True)
bullet(s, Inches(7.2), Inches(2.4), Inches(4.5), Inches(3.5), [
    "\"기준보다 낮습니다\"",
    "\"수치가 기준 범위 밖입니다\"",
    "\"의사 상담을 권장합니다\"",
    "\"이 성분이 도움될 수 있습니다\"",
    "\"약사와 상담 후 결정하세요\"",
    "",
    "\"이 리포트는 의학적 진단이 아닙니다\" 필수 표기",
], sz=14, c=BLACK)

# ── SLIDE 7 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Recommendation Flow. 추천 로직 10단계")
steps_data = [
    ("1", "위험군 필터링", "임산부/만성질환 → 병원"), ("2", "제외 조건", "알레르기+약물 충돌"), 
    ("3", "결핍 가능성", "식단+생활+증상"), ("4", "혈액 보정", "실제 수치 반영"),
    ("5", "우선순위", "중요도×부족"), ("6", "안전성", "권장량/상한 검토"),
    ("7", "성분 매칭", "성분→제품 DB"), ("8", "약사 확인", "최종 승인"),
    ("9", "리포트", "AI+약사 코멘트"), ("10", "피드백", "4주 후 확인"),
]
for i, (num, title, desc) in enumerate(steps_data):
    x = Inches(0.5 + (i % 5) * 2.5)
    y = Inches(1.6 + (i // 5) * 2.8)
    card(s, x, y, Inches(2.2), Inches(2.3), LIGHT_BG if (i // 5) == 0 else RGBColor(0xF5,0xF5,0xF5))
    txt(s, x+Inches(0.1), y+Inches(0.1), Inches(0.4), Inches(0.4), num, sz=20, c=PRIMARY, b=True)
    txt(s, x+Inches(0.5), y+Inches(0.1), Inches(1.5), Inches(0.4), title, sz=14, c=BLACK, b=True)
    txt(s, x+Inches(0.1), y+Inches(0.6), Inches(2.0), Inches(1.5), desc, sz=11, c=GRAY)
footer(s)

# ── SLIDE 8 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Business Model. 수익 구조")
card(s, Inches(0.8), Inches(1.6), Inches(11.5), Inches(1.5), WARN_BG)
txt(s, Inches(1.2), Inches(1.7), Inches(10.5), Inches(0.5), "\"우리는 영양제를 팔지 않습니다. 약국이 더 잘 팔게 해줍니다.\"", sz=18, c=BLACK, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1.2), Inches(2.2), Inches(10.5), Inches(0.8), "약국 B2B 구독 + 건기식 수수료 = 지속 가능한 수익 구조", sz=14, c=GRAY, a=PP_ALIGN.CENTER)

channels = [
    ("약국 B2B 구독", "월 30만 원\n측정기 + AI 시스템\n약사 교육 포함", PRIMARY),
    ("건기식 수수료", "판매액 10~15%\n약국과 협의\n자동 정산", ACCENT),
    ("사용자 프리미엄", "월 3,900원\n상세 리포트\n추세 분석 (v2+)", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(channels):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(3.5), Inches(3.8), Inches(2.5), color)
    txt(s, x+Inches(0.3), Inches(3.7), Inches(3.2), Inches(0.5), title, sz=20, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(4.3), Inches(3.2), Inches(1.5), desc, sz=14, c=WHITE, a=PP_ALIGN.CENTER)

txt(s, Inches(0.8), Inches(6.5), Inches(11), Inches(0.5), "예상 월 매출 (약국 30곳): B2B 900만 원 + 수수료 165만 원 = 1,065만 원", sz=14, c=BLACK, b=True, a=PP_ALIGN.CENTER)
footer(s)

# ── SLIDE 9 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Competition. 경쟁사 분석")
headers = ["구분", "건강검진 앱", "영양제 구독", "약사 상담", "병원 검사", "Nutri.Me"]
rows = [
    ["혈액 데이터",   "✅", "❌", "❌", "✅", "✅ (약국 측정)"],
    ["생활 데이터",   "❌", "✅", "✅", "❌", "✅ (PHR 연동)"],
    ["비용",         "무료", "3만 원", "무료", "10만 원↑", "5천 원"],
    ["시간",         "10분", "5분", "10분", "2시간↑", "10분"],
    ["약국 구매",    "❌", "❌", "✅", "❌", "✅"],
]
for j, h in enumerate(headers):
    x = Inches(0.5 + j * 2.5)
    card(s, x, Inches(1.6), Inches(2.3), Inches(0.7), PRIMARY)
    txt(s, x, Inches(1.65), Inches(2.3), Inches(0.6), h, sz=15, c=WHITE, b=True, a=PP_ALIGN.CENTER)
for i, row in enumerate(rows):
    y = Inches(2.4 + i * 0.85)
    bg_c = LIGHT_BG if i % 2 == 0 else WHITE
    for j, cell in enumerate(row):
        x = Inches(0.5 + j * 2.5)
        card(s, x, y, Inches(2.3), Inches(0.75), bg_c)
        is_me = (j == 5)
        txt(s, x, y+Inches(0.1), Inches(2.3), Inches(0.5), cell, sz=14, c=PRIMARY if is_me else BLACK, b=is_me, a=PP_ALIGN.CENTER)
txt(s, Inches(0.5), Inches(6.8), Inches(11), Inches(0.5), "\"병원보다 싸고, 인터넷보다 정확하고, 약국에서 바로\"", sz=16, c=HIGHLIGHT, b=True, a=PP_ALIGN.CENTER)

# ── SLIDE 10 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Roadmap. 서비스 로드맵")
rm = [
    ("MVP (3개월)", "약국 상담 보조 도구\n룰 기반 NFS\n혈당+지질 4종\n약국 10곳", PRIMARY),
    ("v2 (6개월)", "KNHANES XGBoost 도입\nApple Health 연동\n비타민D/철분 추가\n약국 30곳", ACCENT),
    ("v3 (12개월)", "Fine-tuning 고도화\n제품 DB 확장\n브랜드 B2B 리포트\n약국 100곳", HIGHLIGHT),
]
for i, (title, desc, color) in enumerate(rm):
    x = Inches(0.5 + i * 4.3)
    card(s, x, Inches(1.6), Inches(3.8), Inches(4.0), color)
    txt(s, x+Inches(0.3), Inches(1.8), Inches(3.2), Inches(0.5), title, sz=22, c=WHITE, b=True, a=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.3), Inches(2.5), Inches(3.2), Inches(2.5), desc, sz=15, c=WHITE, a=PP_ALIGN.CENTER)
card(s, Inches(0.8), Inches(6.0), Inches(11.5), Inches(1.0), LIGHT_BG)
txt(s, Inches(1.2), Inches(6.2), Inches(10.5), Inches(0.5), "\"약국에서 시작해서, 건강관리의 첫걸음이 되는 서비스\"", sz=18, c=PRIMARY, b=True, a=PP_ALIGN.CENTER)
footer(s)

# ── SLIDE 11 ──
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s, WHITE)
header(s, "Thank You")
txt(s, Inches(1), Inches(3.0), Inches(11), Inches(1.0), "Nutri.Me", sz=48, c=PRIMARY, b=True, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(4.0), Inches(11), Inches(0.8), "약국에서 3분, AI가 찾는 내 몸에 딱 맞는 영양제", sz=22, c=GRAY, a=PP_ALIGN.CENTER)
txt(s, Inches(1), Inches(5.5), Inches(11), Inches(0.5), "질문 있으시면 받겠습니다", sz=18, c=BLACK, a=PP_ALIGN.CENTER)

output = "D:\\opencodeAI\\Nutri.Me_Presentation.pptx"
prs.save(output)
print(f"PPT saved: {output}")
print(f"Slides: {len(prs.slides)}")
