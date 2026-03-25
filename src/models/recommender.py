"""
recommender.py — 2025 개선판
- 브랜드 필터: 하드 필터(선택 브랜드만) + 소프트 보너스 분리
- 우선순위 복수 선택 + 1/2/3순위 가중치 반영
"""

from src.models.data_loader import load_phones

# ── 순위별 가중치 배율 ────────────────────────────────
RANK_MULTIPLIER = {1: 3.0, 2: 1.8, 3: 1.0}

# ── 기능별 관련 스펙 ─────────────────────────────────
FEATURE_SPEC_MAP = {
    "camera":      {"camera_score": 1.0, "performance_score": 0.2},
    "battery":     {"battery_score": 1.0, "portability_score": 0.2},
    "performance": {"performance_score": 1.0, "camera_score": 0.2},
    "display":     {"display_score": 1.0, "performance_score": 0.2},
    "portability": {"portability_score": 1.0},
    "balanced": {
        "camera_score": 0.4, "battery_score": 0.4,
        "performance_score": 0.4, "display_score": 0.4, "portability_score": 0.4,
    },
}

USAGE_TAG_MAP = {
    "daily":    ["daily", "midrange", "balanced"],
    "gaming":   ["performance", "flagship", "pro"],
    "photo":    ["photo", "pro", "flagship"],
    "business": ["pro", "flagship", "performance"],
    "sns":      ["daily", "compact", "midrange"],
    "first":    ["first-phone", "budget", "value"],
}

OS_BONUS = 3.0   # OS 일치 보너스


def _build_priority_weights(priorities: list[dict]) -> dict:
    """
    [{rank:1, feature:'camera'}, {rank:2, feature:'battery'}, ...]
    → 스펙별 합산 가중치 dict
    """
    combined = {}
    for item in priorities:
        rank    = int(item.get("rank", 1))
        feature = item.get("feature", "balanced")
        mult    = RANK_MULTIPLIER.get(rank, 1.0)
        spec_map = FEATURE_SPEC_MAP.get(feature, FEATURE_SPEC_MAP["balanced"])
        for spec, base_w in spec_map.items():
            combined[spec] = combined.get(spec, 0) + base_w * mult
    return combined if combined else FEATURE_SPEC_MAP["balanced"]


def _compute_score(phone: dict, weights: dict, answers: dict) -> float:
    score = 0.0
    specs = phone["specs"]

    # 1. 우선순위 가중치 합산
    for spec, w in weights.items():
        score += specs.get(spec, 0) * w

    # 2. OS 선호 보너스
    os_pref = answers.get("os_pref", "any")
    if os_pref != "any" and phone.get("os") == os_pref:
        score += OS_BONUS

    # 3. 사용 목적 태그 매칭
    usage     = answers.get("usage", "daily")
    tag_hits  = sum(1 for t in USAGE_TAG_MAP.get(usage, []) if t in phone.get("tags", []))
    score    += tag_hits * 1.2

    # 4. 가격 효율 보너스 (예산 내 저렴할수록 최대 +3점)
    budget = answers.get("budget", 9_999_999)
    price  = phone.get("price", 0)
    if budget > 0 and price > 0:
        score += (1.0 - price / budget) * 3.0

    return round(score, 4)


def recommend(answers: dict, top_n: int = 3) -> list[dict]:
    """
    answers 키:
      budget      int   KRW
      priorities  list  [{rank:1, feature:'camera'}, {rank:2, feature:'battery'}, ...]
                        또는 구버전 호환: priority str
      os_pref     str   'iOS' | 'Android' | 'any'
      usage       str
      brand_pref  str | list  브랜드명 또는 'any'
    """
    phones = load_phones()
    budget = int(answers.get("budget", 9_999_999))

    # ── 브랜드 필터 (하드 필터) ──────────────────────
    brand_pref = answers.get("brand_pref", "any")
    if isinstance(brand_pref, str):
        brand_pref = [brand_pref]
    brand_pref = [b.strip() for b in brand_pref if b.strip() and b.strip().lower() != "any"]

    # 예산 필터
    filtered = [p for p in phones if p.get("price", 0) <= budget]
    if not filtered:
        filtered = sorted(phones, key=lambda p: p.get("price", 0))[:top_n * 5]

    # 브랜드 하드 필터 적용 (선택된 브랜드만, 결과 없으면 필터 해제)
    if brand_pref:
        brand_lower = [b.lower() for b in brand_pref]
        brand_filtered = [p for p in filtered if p.get("brand", "").lower() in brand_lower]
        if brand_filtered:
            filtered = brand_filtered
        # 결과가 없을 경우 필터 해제 (폴백)

    # ── 우선순위 가중치 ──────────────────────────────
    # 신규: priorities 리스트 우선, 구버전 priority 문자열 폴백
    priorities = answers.get("priorities")
    if priorities:
        weights = _build_priority_weights(priorities)
    else:
        feature = answers.get("priority", "balanced")
        weights = _build_priority_weights([{"rank": 1, "feature": feature}])

    # ── 점수 산출 및 정렬 ────────────────────────────
    scored = []
    for phone in filtered:
        pc = dict(phone)
        pc["score"] = _compute_score(phone, weights, answers)
        scored.append(pc)

    scored.sort(key=lambda p: p["score"], reverse=True)
    return scored[:top_n]


def get_brand_list() -> list[str]:
    from collections import Counter
    phones = load_phones()
    counts = Counter(p["brand"] for p in phones)
    return [b for b, _ in counts.most_common(15)]
