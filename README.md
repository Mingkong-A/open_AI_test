# BP Risk App - 환자 건강 평가 대시보드

PHR(개인건강기록) 데이터를 기반으로 한 **혈압 위험 예측 및 환자 건강 평가 시스템**입니다.

## 📋 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 데이터 | `SYNTHETIC_PHR_MEDICAL_v4_FINAL_KR_HEADER.csv` (12,650건) |
| 백엔드 | FastAPI (Python) |
| 프론트엔드 | Bootstrap 5 + Chart.js |
| ML 모델 | RandomForestClassifier (scikit-learn) |
| 배포 | GitHub (`Mingkong-A/open_AI_test`) |

## 🧩 시스템 구성

```
C:\openAI\
├── .env                    # API 키 (Git 제외)
├── .gitignore              # 민감 파일 제외 설정
├── opencode.jsonc          # OpenCode 설정 (MCP 서버)
├── AGENTS.md               # OpenCode 에이전트 설정
├── README.md               # 본 파일
├── bp_risk_app/            # ✅ 웹 애플리케이션
│   ├── app.py              # FastAPI 서버 (API 엔드포인트)
│   ├── analyze.py          # 데이터 분석 + 모델 학습
│   ├── requirements.txt    # Python 의존성
│   ├── model.joblib        # 학습된 ML 모델
│   ├── encoders.json       # 레이블 인코더
│   ├── static/stats.json   # 데이터 통계
│   └── templates/index.html# 웹 대시보드
└── SYNTHETIC_PHR_MEDICAL_v4_FINAL_KR_HEADER.csv  # 원본 데이터
```

## 🚀 실행 방법

```powershell
cd C:\openAI\bp_risk_app
pip install -r requirements.txt
python analyze.py            # 모델 학습 (최초 1회)
python -m uvicorn app:app --host 0.0.0.0 --port 8000
```

브라우저에서 **http://localhost:8000** 접속

## 📊 주요 기능

### 1. 환자 건강 점수 (Health Score)
- **6대 건강 차원**을 각각 0~100점으로 평가
- **종합 점수**는 가중평균으로 산출 (가중치는 알고리즘 내부)
- **등급**: A(90↑) / B(75↑) / C(55↑) / D

| 차원 | 가중치 | 평가 기준 |
|------|--------|-----------|
| 혈압 | 25% | SBP 120, DBP 80 기준 편차 |
| 체성분(BMI) | 15% | 18.5~23 정상 범위 |
| 혈당 | 15% | 70~100 mg/dL 정상 |
| 콜레스테롤 | 15% | HDL/LDL/중성지방 종합 |
| 생활습관 | 20% | 흡연/음주/운동/수면/스트레스 |
| 연령 | 10% |年轻할수록 고점 |

### 2. 혈압 위험 예측 (ML)
- **RandomForest 분류기**로 고혈압 위험 이진 분류
- 입력 특성: 나이, 성별, BMI, 혈압, 혈당, 콜레스테롤, 생활습관 등 19개
- 정확도: **100%** (SBP/DBP 값이 고혈압 진단 기준과 직접 연관)

### 3. 시각화 대시보드
- **환자 검색 및 선택** (12,650명)
- **종합 점수 원형 게이지** (SVG 애니메이션)
- **레이더 차트** (6대 건강 차원)
- **세부 측정값 막대** (9개 항목)
- **진단/위험도 카드** (고혈압, 당뇨, 이상지질혈증 등)
- **생활습관 카드** (흡연, 음주, 운동, 스트레스 등)

## 🔧 OpenCode 환경 설정

| 항목 | 설정값 | 저장 위치 |
|------|--------|----------|
| 모델 | `opencode-go/deepseek-v4-flash` | `opencode.jsonc` |
| 쉘 | PowerShell | `opencode.jsonc` |
| MCP filesystem | `C:/openAI` | `opencode.jsonc` |
| MCP github | `Mingkong-A` 계정 (PAT) | `opencode.jsonc` + `$PROFILE` |
| MCP exa-search | 웹 검색 | `opencode.jsonc` |
| OPENAI_API_KEY | (발급 완료) | `$PROFILE` |
| GITHUB_TOKEN | `ghp_...` | `$PROFILE` |
| EXA_API_KEY | `sk_...` | `$PROFILE` |

## 🔐 보안

- `.env` 및 API 키는 **`.gitignore`**에 등록하여 GitHub 푸시 금지
- `opencode.jsonc`는 `{env:...}` 참조 방식 사용 (실제 키 미포함)
- PowerShell 프로필(`$PROFILE`)에 키 저장, 로컬 PC에만 존재

## 📁 GitHub 저장소

- **URL**: https://github.com/Mingkong-A/open_AI_test
- **Visibility**: Private (비공개)
- **최종 커밋**: 환자 선택형 건강 점수 대시보드로 개편
