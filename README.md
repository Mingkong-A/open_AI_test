# Nutri.Me — 약국 기반 AI 맞춤 영양제 추천 플랫폼

> 검진 데이터 + 자가 측정 + 생활습관 → AI 분석 → 약사 확인 → 맞춤 추천 → **3개월 후 재측정으로 효과 증명**

## 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 서비스 | Nutri.Me — 동네 약국 기반 AI 맞춤 영양제 추천 |
| 핵심 차별점 | 실측 데이터 기반, 재측정 효과 증명, 낭비 리포트(끊어도 될 영양제 안내) |
| AI | OCR + LLM 파싱 / XGBoost (KNHANES) / SHAP 설명 가능 |
| 배포 | GitHub (`Mingkong-A/open_AI_test`) |

## 시스템 구성

```
D:\openAI\
├── 프로젝트_기획서_수정본.md       # 본 기획서 (수정본)
├── 프로젝트_기획서.md              # 기획서 초안
├── 프로젝트_기획서_최종.md         # 기획서 최종본
├── UI_디자인_명세서.md             # UI 디자인 명세
├── PHR_데이터_정의서.md            # PHR 데이터 정의
├── ML_파이프라인_설명.md           # ML 파이프라인 설명
├── PPT_제작_가이드.md              # PPT 제작 가이드
├── 발표_대본.md                    # 발표 대본
├── nutrime_mockup.html             # UI 목업 (HTML)
├── prototype/                      # 프로토타입
│   ├── app.py                      # FastAPI 서버
│   ├── ui_mockup.html              # 추가 UI 목업
│   ├── train_model.py              # 모델 학습
│   ├── models/                     # XGBoost 모델
│   └── shap_results.json           # SHAP 분석 결과
├── make_ppt.py                     # PPT 생성 스크립트
├── Nutri.Me_Presentation.pptx      # 발표 자료
└── opencode.jsonc                  # OpenCode 설정
```

## 핵심 기능

1. **검진 결과 OCR 업로드** — 결과지 사진 촬영 → AI가 수치 자동 추출
2. **AI 영양 분석** — 실측값 판정 + 미측정 영양소 ML 추정 + SHAP 근거 설명
3. **약사 확인 시스템** — AI 분석 → 약사 검토 → 승인/수정/반려
4. **낭비 리포트** — "이미 충분한 성분"을 알려 불필요한 영양제 정리 유도
5. **재측정 클로즈드루프** — 3개월 후 재측정 → 개선 여부 실측 확인
6. **보호자(가족) 모드** — 자녀가 부모님 건강 리포트 관리

## 기술 스택

| 영역 | 기술 |
|------|------|
| 백엔드 | FastAPI (Python) |
| ML | XGBoost, SHAP, KNHANES 데이터 |
| OCR | Tesseract + LLM 파싱 |
| 프론트엔드 | HTML/CSS (Pretendard) |
| 데이터 | KNHANES (질병관리청 무료 제공) |

## GitHub 저장소

- **URL**: https://github.com/Mingkong-A/open_AI_test
- **Visibility**: Private (비공개)
