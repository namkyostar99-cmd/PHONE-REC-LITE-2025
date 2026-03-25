# 📱 PHONE-REC-LITE-2025

> **휴대폰 매장 알바를 위한 스마트폰 추천 서비스**  
> 고객의 예산·용도·우선순위를 4단계 설문으로 수집해 최적 기기 TOP 3를 즉시 추천합니다.

---

## 📌 프로젝트 개요

매장 알바생이 고객 상담 시 빠르게 활용할 수 있도록 설계된 경량 웹 서비스입니다.  
무거운 AI 모델 없이 **Rule-based 가중치 합산 알고리즘**만으로 동작하여 저사양 서버(EC2 free tier 등)에서도 실행 가능합니다.

| 항목 | 내용 |
|------|------|
| 데이터 | 2025 글로벌 스마트폰 **930개** (19개 브랜드) |
| 백엔드 | Python · Flask |
| 프론트 | Jinja2 · Vanilla JS · CSS |
| 의존성 | `flask` 단일 패키지 (AI 라이브러리 없음) |

---

## 🗂️ 디렉토리 구조

```
PHONE-REC-LITE-2025/
├── app.py                          # Flask 라우팅 전담
├── requirements.txt
├── data/
│   └── phones_metadata.json        # 930개 기기 데이터 (DB 대신 JSON 캐싱)
└── src/
    ├── models/
    │   ├── data_loader.py          # JSON 1회 로드 → 서버 메모리 캐시
    │   └── recommender.py          # 가중치 합산 추천 엔진 (핵심 로직)
    ├── static/
    │   ├── css/styles.css
    │   └── js/survey_logic.js      # 순위 선택 UI, 브랜드 체크박스
    └── templates/
        ├── layout.html
        ├── common/                 # header.html, footer.html
        └── content/
            ├── index.html          # 시작 페이지
            ├── survey.html         # 설문 페이지
            └── result.html         # 추천 결과 페이지
```

---

## ⚙️ 설치 및 실행

### 요구사항

- Python 3.10 이상

### 설치

```bash
git clone https://github.com/{your-username}/PHONE-REC-LITE-2025.git
cd PHONE-REC-LITE-2025
pip install -r requirements.txt
```

### 실행

```bash
python app.py
```

브라우저에서 `http://localhost:5000` 접속

### 프로덕션 배포 (예: EC2)

```bash
pip install gunicorn
gunicorn -w 2 -b 0.0.0.0:5000 app:app
```

---

## 🖥️ 화면 구성

### 1. 시작 페이지 `/`
서비스 소개 및 추천 시작 버튼

### 2. 설문 페이지 `/survey`

| 질문 | 입력 방식 | 선택지 |
|------|-----------|--------|
| Q1 예산 | 단일 선택 | ~200 / ~400 / ~600 / ~800 / ~1000 USD / 제한없음 |
| Q2 사용 목적 | 단일 선택 | 일상·SNS / 사진·영상 / 게임 / 업무 / 첫스마트폰 / 패션 |
| Q3 중요 기능 우선순위 | **1·2·3순위 클릭 선택** | 카메라 / 배터리 / 성능 / 디스플레이 / 휴대성 / 균형 |
| Q4 OS / 브랜드 | OS 단일 + 브랜드 **복수 선택** | Android / iOS / 무관 + 15개 브랜드 |

### 3. 결과 페이지 `/result`
- 선택 조건 요약 태그 표시
- 1·2·3순위 기능 표시
- TOP 3 카드: 기기명 · 출고가(USD/KRW) · 프로세서 · 스펙 바 · 상세 스펙 칩

---

## 🧠 추천 알고리즘

`src/models/recommender.py`의 4단계 점수 계산:

```
최종 점수 = 우선순위 가중치 합산
          + OS 일치 보너스 (+3.0)
          + 사용 목적 태그 매칭 (히트당 +1.2)
          + 가격 효율 보너스 (예산 여유분 비례 최대 +3.0)
```

### 순위별 가중치 배율

| 순위 | 배율 |
|------|------|
| 1순위 | × 3.0 |
| 2순위 | × 1.8 |
| 3순위 | × 1.0 |

### 브랜드 필터 방식

브랜드 선택 시 **하드 필터** 적용 — 선택 브랜드 기기만 후보군에 포함합니다.  
선택 브랜드 내 예산 조건을 만족하는 기기가 없을 경우 필터를 자동 해제(폴백)합니다.

---

## 🔌 API

| Method | Endpoint | 설명 |
|--------|----------|------|
| `GET` | `/` | 시작 페이지 |
| `GET` | `/survey` | 설문 페이지 |
| `GET` | `/result` | 추천 결과 (쿼리 파라미터로 설문 응답 전달) |
| `POST` | `/api/recommend` | JSON으로 추천 결과 반환 |
| `GET` | `/api/phones` | 전체 기기 목록 |
| `GET` | `/api/phone/<id>` | 단일 기기 상세 정보 |

### POST `/api/recommend` 예시

**Request**
```json
{
  "budget": 822000,
  "priorities": [
    {"rank": 1, "feature": "camera"},
    {"rank": 2, "feature": "battery"}
  ],
  "os_pref": "Android",
  "usage": "photo",
  "brand_pref": ["Samsung"]
}
```

**Response**
```json
{
  "status": "ok",
  "results": [
    {
      "id": "samsung_galaxy_s23_ultra_128gb",
      "brand": "Samsung",
      "name": "Galaxy S23 Ultra 128GB",
      "price": 1647260,
      "price_usd": 1202,
      "processor": "Snapdragon 8 Gen 2",
      "specs": {
        "camera_score": 10,
        "battery_score": 9,
        ...
      },
      "score": 54.7
    }
  ]
}
```

### GET `/result` 쿼리 파라미터

| 파라미터 | 타입 | 예시 |
|----------|------|------|
| `budget` | int (KRW) | `822000` |
| `rank1` | string | `camera` |
| `rank2` | string | `battery` |
| `rank3` | string | `performance` |
| `os_pref` | string | `Android` \| `iOS` \| `any` |
| `usage` | string | `daily` \| `photo` \| `gaming` \| `business` \| `sns` \| `first` |
| `brand_pref` | string (복수 가능) | `Samsung` |

---

## 📊 데이터셋

`data/phones_metadata.json`에 930개 기기 정보가 저장됩니다.

- **출처**: Mobiles Dataset 2025 (Kaggle)
- **포함 브랜드**: Apple, Samsung, Google, Oppo, Vivo, Xiaomi, OnePlus, Honor, Motorola, Realme, Infinix, Huawei, POCO, Tecno, Lenovo 등 19개
- **포함 필드**: 기기명, 출고가(USD·KRW), 프로세서, RAM, 배터리, 카메라, 화면 크기, 무게, 출시 연도, 추천 점수 5종

### 기기 데이터 추가

별도 제공되는 [`phone-data-tool`](../phone-data-tool)을 사용해 엑셀/CSV로 기기를 추가할 수 있습니다.

```bash
# 새 기기 추가 후 기존 JSON에 병합
python convert.py new_phones.xlsx --merge --out ../PHONE-REC-LITE-2025/data/phones_metadata.json
```

---

## 🪶 서버 최적화 전략

| 전략 | 내용 |
|------|------|
| JSON 캐싱 | 서버 시작 시 1회 로드 후 메모리 유지, 재조회 없음 |
| 모델 미사용 | `.h5` / `.pt` 등 AI 모델 파일 없음, CPU 점유 거의 0% |
| 단일 의존성 | `flask` 외 추가 패키지 불필요 |
| 정적 파일 | 이미지는 WebP 형식 권장 (`src/static/images/phones/`) |

---

## 📝 라이선스

MIT License

---

## 🤝 기여

1. 이 저장소를 Fork합니다.
2. feature 브랜치를 생성합니다. (`git checkout -b feature/기능명`)
3. 변경사항을 커밋합니다. (`git commit -m 'Add: 기능 설명'`)
4. 브랜치에 Push합니다. (`git push origin feature/기능명`)
5. Pull Request를 생성합니다.
