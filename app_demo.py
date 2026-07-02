"""
Nutri.Me AI 데모 — 영양제 기능 분석 + 맞춤 추천 + KNHANES ML
"""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

# ── 영양제 DB (기능 분석 포함) ──
SUPPLEMENTS = [
    # 비타민
    {"id":1,"name":"비타민D 1000IU","company":"종근당건강","price":15000,"cost_per_day":500,"dose":"1일 1캡슐",
     "target":"vitamin_d","functions":["면역력 강화","뼈 건강","칼슘 흡수 도움","기분 개선"],
     "ingredients":"비타민D3 1000IU","upper_limit":"25%","pregnancy":"주의","allergy":[]},
    {"id":2,"name":"비타민D 2000IU","company":"고려은단","price":18000,"cost_per_day":600,"dose":"1일 1캡슐",
     "target":"vitamin_d","functions":["면역력 강화","뼈 건강","칼슘 흡수 도움","기분 개선"],
     "ingredients":"비타민D3 2000IU","upper_limit":"50%","pregnancy":"주의","allergy":[]},
    {"id":3,"name":"비타민C 1000mg","company":"고려은단","price":9000,"cost_per_day":300,"dose":"1일 1정",
     "target":"vitamin_c","functions":["항산화","피로 회복","면역력 강화","피부 건강"],
     "ingredients":"비타민C 1000mg","upper_limit":"100%","pregnancy":"안전","allergy":[]},
    {"id":4,"name":"비타민B 컴플렉스","company":"나우푸드","price":16000,"cost_per_day":530,"dose":"1일 1캡슐",
     "target":"vitamin_b","functions":["에너지 생성","신경계 건강","피로 회복","스트레스 완화"],
     "ingredients":"B1,B2,B6,B12,엽산,비오틴","upper_limit":"안전","pregnancy":"적합","allergy":[]},
    {"id":5,"name":"고함량 비타민B","company":"솔가","price":28000,"cost_per_day":930,"dose":"1일 1정",
     "target":"vitamin_b","functions":["에너지 생성","신경계 건강","피로 회복","집중력 향상"],
     "ingredients":"B1 50mg,B6 50mg,B12 500mcg","upper_limit":"안전","pregnancy":"주의","allergy":[]},
    # 미네랄
    {"id":6,"name":"철분/엽산","company":"종근당건강","price":18000,"cost_per_day":600,"dose":"1일 1캡슐",
     "target":"iron","functions":["빈혈 예방","에너지 생성","면역력 강화","여성 건강"],
     "ingredients":"철분 15mg,엽산 400mcg","upper_limit":"60%","pregnancy":"적합","allergy":["유당"]},
    {"id":7,"name":"마그네슘 250mg","company":"솔가","price":22000,"cost_per_day":730,"dose":"1일 1정",
     "target":"magnesium","functions":["스트레스 완화","수면 질 개선","근육 이완","심장 건강"],
     "ingredients":"마그네슘 250mg","upper_limit":"30%","pregnancy":"주의","allergy":[]},
    {"id":8,"name":"마그네슘 400mg","company":"종근당건강","price":28000,"cost_per_day":930,"dose":"1일 1정",
     "target":"magnesium","functions":["스트레스 완화","수면 질 개선","근육 이완","심장 건강"],
     "ingredients":"마그네슘 400mg","upper_limit":"50%","pregnancy":"주의","allergy":[]},
    # 오메가
    {"id":9,"name":"오메가3 1000mg","company":"종근당건강","price":25000,"cost_per_day":1670,"dose":"1일 2캡슐",
     "target":"omega3","functions":["심혈관 건강","뇌 기능","관절 건강","항염증"],
     "ingredients":"EPA 500mg,DHA 250mg","upper_limit":"안전","pregnancy":"적합","allergy":["어류"]},
    {"id":10,"name":"rTG 오메가3","company":"나우푸드","price":32000,"cost_per_day":2130,"dose":"1일 2소프트젤",
     "target":"omega3","functions":["심혈관 건강","뇌 기능","관절 건강","항염증"],
     "ingredients":"EPA 800mg,DHA 400mg (rTG형)","upper_limit":"안전","pregnancy":"적합","allergy":["어류"]},
    # 복합
    {"id":11,"name":"종합비타민","company":"센트륨","price":25000,"cost_per_day":830,"dose":"1일 1정",
     "target":"multivitamin","functions":["종합 영양 보충","기초 건강 유지","에너지 생성"],
     "ingredients":"비타민 12종 + 미네랄 8종","upper_limit":"안전","pregnancy":"주의","allergy":[]},
    {"id":12,"name":"유산균","company":"종근당건강","price":22000,"cost_per_day":730,"dose":"1일 1캡슐",
     "target":"probiotic","functions":["장 건강","면역력 강화","소화 개선","변비 완화"],
     "ingredients":"유산균 100억 CFU","upper_limit":"안전","pregnancy":"안전","allergy":["유당"]},
    {"id":13,"name":"아연 25mg","company":"솔가","price":12000,"cost_per_day":400,"dose":"1일 1정",
     "target":"zinc","functions":["면역력 강화","피부 건강","모발 건강","항산화"],
     "ingredients":"아연 25mg","upper_limit":"80%","pregnancy":"안전","allergy":[]},
]

# ── 기능 분석 엔진 ──
def analyze_health(blood, lifestyle):
    """사용자 건강 상태 분석 → 필요한 기능/영양소 도출"""
    needs = []  # (영양소타겟, 필요기능, 중요도)
    
    # 혈당
    if blood.get("glucose", 0) > 100:
        needs.append(("vitamin_b","혈당 관리 도움,에너지 생성",1))
        needs.append(("magnesium","혈당 조절 지원",1))
    # 콜레스테롤
    if blood.get("total_chol", 0) > 200:
        needs.append(("omega3","심혈관 건강,항염증",1))
    if blood.get("hdl", 0) < 40:
        needs.append(("omega3","HDL 개선 도움",2))
    # 생활습관
    lifestyle = lifestyle or {}
    if lifestyle.get("stress", 0) > 6:
        needs.append(("magnesium","스트레스 완화,수면 질 개선",0))
        needs.append(("vitamin_b","신경계 건강,스트레스 완화",1))
    if lifestyle.get("sleep", 0) < 6:
        needs.append(("magnesium","수면 질 개선",1))
        needs.append(("vitamin_b","에너지 생성,피로 회복",2))
    if lifestyle.get("diet") == "vegan":
        needs.append(("vitamin_b","채식 보충",0))
        needs.append(("iron","철분 보충",0))
    if lifestyle.get("smoke"):
        needs.append(("vitamin_c","항산화,면역력 강화",1))
        needs.append(("zinc","면역력 강화",2))
    if lifestyle.get("exercise", 0) < 1:
        needs.append(("vitamin_d","뼈 건강,면역력 강화",1))
    
    # ML 예측 결과 기반 (비타민D)
    return needs

def recommend(needs):
    """영양제 DB에서 필요한 기능 매칭 → 추천"""
    matched = []
    used = set()
    # 중요도 순 정렬
    needs_sorted = sorted(needs, key=lambda x: x[2])
    for target, func, priority in needs_sorted:
        for sup in SUPPLEMENTS:
            if sup["id"] in used: continue
            if sup["target"] == target:
                matched.append({**sup, "reason": func, "priority": priority})
                used.add(sup["id"])
                break
    # 중요도순 + 가격순 정렬
    matched.sort(key=lambda x: (x["priority"], x["cost_per_day"]))
    return matched[:5]

# ── (ML 모델은 데이터 확보 후 추가 예정) ──

app = FastAPI(title="Nutri.Me AI 데모")

class UserInput(BaseModel):
    age: int; gender: str; height: float; weight: float
    glucose: float; total_chol: float; hdl: float; triglyceride: float
    smoking: bool; stress: int; sleep: float; indoor: float; exercise: int



HTML = """
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Nutri.Me AI 데모</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
  :root{
    --canvas:#E7ECE8; --ink:#10201A; --ink-soft:#5C6B64; --ink-faint:#8A968F;
    --brand:#14574A; --brand-deep:#0E3F35; --jade:#2BA37C; --jade-soft:#E4F3EC;
    --sun:#C98A22; --clay:#B4584A; --clay-soft:#F7E7E3;
    --surface:#FFFFFF; --surface-2:#F4F7F5; --line:#DEE6E1;
    --sans:"Pretendard",sans-serif; --mono:"IBM Plex Mono",monospace;
  }
  *{box-sizing:border-box;margin:0}
  body{background:var(--canvas);color:var(--ink);font-family:var(--sans);padding:32px 20px}
  .wrap{max-width:1200px;margin:0 auto}
  h1{font-size:24px;font-weight:800;margin-bottom:4px}
  h1 span{color:var(--jade)}
  .sub{color:var(--ink-soft);font-size:14px;margin-bottom:28px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}
  @media(max-width:720px){.grid{grid-template-columns:1fr}}
  .card{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:20px;margin-bottom:16px}
  .card h2{font-size:14px;font-weight:700;margin-bottom:14px;color:var(--brand)}
  .field{margin-bottom:12px}
  .field label{display:block;font-size:12px;font-weight:600;color:var(--ink-soft);margin-bottom:4px}
  .field input,.field select{width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:10px;
    font-family:var(--sans);font-size:13px;background:var(--surface);color:var(--ink);outline:0}
  .field input:focus,.field select:focus{border-color:var(--jade);box-shadow:0 0 0 2px var(--jade-soft)}
  .field .hint{font-size:10px;color:var(--ink-faint);margin-top:2px}
  .row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  button{background:var(--jade);color:#fff;border:0;border-radius:12px;padding:14px 24px;
    font-family:var(--sans);font-size:14px;font-weight:700;width:100%;cursor:pointer;transition:.2s}
  button:hover{background:var(--brand)}
  button:disabled{opacity:.5;cursor:not-allowed}

  .result{margin-top:16px}
  .score-card{background:var(--brand);color:#fff;border-radius:14px;padding:16px;margin-bottom:12px}
  .score-card .label{font-size:11px;opacity:.8}
  .score-card .value{font-family:var(--mono);font-size:24px;font-weight:600;margin:4px 0}
  .score-card .value small{font-size:13px;opacity:.7}
  .score-card .status{font-size:11px;font-weight:700;padding:3px 10px;border-radius:999px;display:inline-block}
  .status.low{background:var(--clay);color:#fff}
  .status.ok{background:var(--jade);color:#fff}.status.warn{background:var(--sun);color:#fff}

  .checkup-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}
  .checkup-item{padding:8px;background:var(--surface-2);border-radius:8px;text-align:center}
  .checkup-item .cv{font-family:var(--mono);font-size:15px;font-weight:600}
  .checkup-item .cl{font-size:10px;color:var(--ink-soft)}
  .checkup-item .cs{font-size:9px;font-weight:600;margin-top:2px;display:inline-block;padding:1px 6px;border-radius:999px}
  .green{color:green}.yellow{color:#a67c00}.red{color:red}

  .shap-item{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid var(--line);font-size:12px}
  .shap-item .sn{min-width:54px;color:var(--ink-soft)}
  .shap-item .sb{height:7px;border-radius:4px;flex:1}
  .shap-item .sb.pos{background:var(--jade)}
  .shap-item .sb.neg{background:var(--clay)}
  .shap-item .sv{font-family:var(--mono);font-size:11px;color:var(--ink-soft);min-width:40px;text-align:right}

  .rec-card{background:var(--surface);border:1px solid var(--jade);border-radius:14px;padding:14px;margin-bottom:10px}
  .rec-card .rc-h{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}
  .rec-card .rc-n{font-size:13px;font-weight:700}
  .rec-card .rc-p{font-family:var(--mono);font-size:12px;color:var(--ink-soft)}
  .rec-card .rc-f{font-size:11px;color:var(--jade);margin:2px 0}
  .rec-card .rc-d{font-size:10px;color:var(--ink-faint)}
  .rec-priority{display:inline-block;font-size:9px;font-weight:700;padding:2px 7px;border-radius:999px;margin-right:6px}
  .rec-priority.p0{background:var(--brand);color:#fff}
  .rec-priority.p1{background:var(--jade-soft);color:var(--brand)}
  .rec-priority.p2{background:var(--surface-2);color:var(--ink-soft)}
</style>
</head>
<body>
<div class="wrap">
  <h1>Nutri<span>.</span>Me</h1>
  <p class="sub">건강검진 + 생활습관 분석 → 맞춤 영양제 추천 (KNHANES ML + 기능 매칭)</p>

  <div class="grid">
    <div>
      <form id="demoForm">
        <div class="card">
          <h2>건강검진 데이터</h2>
          <div class="row">
            <div class="field"><label>나이</label><input type="number" id="age" value="45" min="20" max="80"></div>
            <div class="field"><label>성별</label><select id="gender"><option value="female">여성</option><option value="male">남성</option></select></div>
          </div>
          <div class="row">
            <div class="field"><label>키 (cm)</label><input type="number" id="height" value="162" min="140" max="200"></div>
            <div class="field"><label>몸무게 (kg)</label><input type="number" id="weight" value="58" min="30" max="150"></div>
          </div>
          <div class="row">
            <div class="field"><label>공복혈당</label><input type="number" id="glucose" value="108"><span class="hint">정상 70~100</span></div>
            <div class="field"><label>총콜레스테롤</label><input type="number" id="total_chol" value="224"><span class="hint">정상 125~200</span></div>
          </div>
          <div class="row">
            <div class="field"><label>HDL</label><input type="number" id="hdl" value="48"><span class="hint">정상 40~60</span></div>
            <div class="field"><label>중성지방</label><input type="number" id="triglyceride" value="132"><span class="hint">정상 50~150</span></div>
          </div>
        </div>
        <div class="card">
          <h2>생활습관</h2>
          <div class="row">
            <div class="field"><label>스트레스</label><select id="stress"><option value="1">1</option><option value="2">2</option><option value="3">3</option><option value="4">4</option><option value="5">5</option><option value="6">6</option><option value="7" selected>7</option><option value="8">8</option><option value="9">9</option><option value="10">10</option></select></div>
            <div class="field"><label>운동</label><select id="exercise"><option value="0" selected>거의 안함</option><option value="1">주 1~2회</option><option value="2">주 3회+</option></select></div>
          </div>
          <div class="row">
            <div class="field"><label>수면</label><select id="sleep"><option value="4">4시간 미만</option><option value="5">5시간</option><option value="6">6시간</option><option value="6.5" selected>6~7시간</option><option value="7">7시간</option><option value="8">8시간+</option></select></div>
            <div class="field"><label>흡연</label><select id="smoking"><option value="false" selected>비흡연</option><option value="true">흡연</option></select></div>
          </div>
        </div>
        <button type="submit" id="analyzeBtn">분석 & 추천 받기</button>
      </form>
    </div>

    <div id="resultPanel">
      <div class="card" id="resultCard">
        <h2>분석 결과</h2>
        <div id="resultContent">
          <div style="text-align:center;padding:30px 20px;color:var(--ink-faint);font-size:13px">
            왼쪽 정보를 입력하고<br><strong style="color:var(--brand)">"분석 & 추천 받기"</strong>를 눌러주세요
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<script>
document.getElementById('demoForm').addEventListener('submit', async function(e) {
  e.preventDefault();
  const btn = document.getElementById('analyzeBtn');
  const panel = document.getElementById('resultContent');
  btn.disabled = true;
  btn.textContent = '분석 중...';
  panel.innerHTML = '<div style="text-align:center;padding:20px;color:var(--ink-soft)"><span style="display:inline-block;width:18px;height:18px;border:2px solid var(--line);border-top-color:var(--jade);border-radius:50%;animation:spin .8s linear infinite;margin-right:8px;vertical-align:middle"></span>분석 및 추천 생성 중...</div>';

  const data = {
    age: parseInt(document.getElementById('age').value),
    gender: document.getElementById('gender').value,
    height: parseFloat(document.getElementById('height').value),
    weight: parseFloat(document.getElementById('weight').value),
    glucose: parseFloat(document.getElementById('glucose').value),
    total_chol: parseFloat(document.getElementById('total_chol').value),
    hdl: parseFloat(document.getElementById('hdl').value),
    triglyceride: parseFloat(document.getElementById('triglyceride').value),
    smoking: document.getElementById('smoking').value === 'true',
    stress: parseInt(document.getElementById('stress').value),
    sleep: parseFloat(document.getElementById('sleep').value),
    indoor: 8,
    exercise: parseInt(document.getElementById('exercise').value)
  };

  try {
    const res = await fetch('/api/analyze', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const r = await res.json();

    const ck = r.checkup;
    function cs(val, lo, hi) { return val < lo ? '낮음' : val > hi ? '높음' : '정상'; }

    // 추천 목록 HTML
    let recHtml = '';
    if (r.recommendations && r.recommendations.length > 0) {
      for (const rec of r.recommendations) {
        const pLabel = rec.priority === 0 ? '최우선' : rec.priority === 1 ? '권장' : '보조';
        const pClass = 'p' + rec.priority;
        recHtml += `
          <div class="rec-card">
            <div class="rc-h">
              <span class="rc-n"><span class="rec-priority ${pClass}">${pLabel}</span>${rec.name}</span>
              <span class="rc-p">${rec.price.toLocaleString()}원</span>
            </div>
            <div class="rc-f">${rec.reason}</div>
            <div class="rc-d">${rec.company} | ${rec.dose} | 1일 ${rec.cost_per_day.toLocaleString()}원</div>
          </div>`;
      }
    }

    panel.innerHTML = `
      <div style="margin-bottom:12px;padding:10px 12px;background:var(--jade-soft);border-radius:10px;font-size:12px;font-weight:700;color:var(--brand);text-align:center">
        영양제 기능 분석 기반 맞춤 추천 (13종 DB)
      </div>

      ${recHtml}

      <div style="margin:14px 0 10px;padding:10px 12px;background:var(--surface-2);border-radius:10px;font-size:11px;color:var(--ink-soft);line-height:1.6">
        <strong>추천 기준:</strong> 검진 결과(혈당/콜레스테롤) + 생활습관(스트레스/수면/운동/흡연)을 분석하여<br>
        부족할 가능성이 높은 영양 성분을 기능 매칭 방식으로 추천합니다.<br>
        <span style="color:var(--ink-faint);font-size:10px">※ ML 예측 모델은 KNHANES 건강설문(HS) 데이터 확보 후 추가 예정</span>
      </div>

      <h2 style="font-size:13px;font-weight:700;color:var(--brand);margin:12px 0 8px">검진 결과</h2>
      <div class="checkup-grid">
        <div class="checkup-item"><div class="cv">${ck.glucose}</div><div class="cl">공복혈당</div><div class="cs" style="color:${ck.glucose>100?'red':'green'}">${cs(ck.glucose,70,100)}</div></div>
        <div class="checkup-item"><div class="cv">${ck.total_chol}</div><div class="cl">총콜레스테롤</div><div class="cs" style="color:${ck.total_chol>200?'red':'green'}">${cs(ck.total_chol,125,200)}</div></div>
        <div class="checkup-item"><div class="cv">${ck.hdl}</div><div class="cl">HDL</div><div class="cs" style="color:${ck.hdl<40?'red':'green'}">${cs(ck.hdl,40,60)}</div></div>
        <div class="checkup-item"><div class="cv">${ck.triglyceride}</div><div class="cl">중성지방</div><div class="cs" style="color:${ck.triglyceride>150?'red':'green'}">${cs(ck.triglyceride,50,150)}</div></div>
      </div>
    `;
  } catch(e) {
    panel.innerHTML = '<div style="text-align:center;padding:20px;color:var(--clay)">오류가 발생했습니다. 새로고침 후 다시 시도해주세요.</div>';
  }
  btn.disabled = false;
  btn.textContent = '분석 & 추천 받기';
});
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.post("/api/analyze")
async def analyze(user: UserInput):
    bmi = round(user.weight / ((user.height/100)**2), 1)
    blood = {"glucose": user.glucose, "total_chol": user.total_chol, "hdl": user.hdl, "triglyceride": user.triglyceride}
    lifestyle = {"stress": user.stress, "sleep": user.sleep, "smoke": user.smoking, "exercise": user.exercise}
    
    needs = analyze_health(blood, lifestyle)
    recs = recommend(needs)
    
    return {
        "bmi": bmi,
        "checkup": blood,
        "recommendations": recs
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
