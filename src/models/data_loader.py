"""
data_loader.py
JSON 파일에서 휴대폰 스펙 데이터를 로드하는 모듈.
서버 시작 시 1회만 로드하여 메모리에 캐싱.
"""

import json
import os

_cache = None

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../data/phones_metadata.json")


def load_phones(force_reload=False):
    global _cache
    if _cache is None or force_reload:
        abs_path = os.path.abspath(DATA_PATH)
        with open(abs_path, "r", encoding="utf-8") as f:
            _cache = json.load(f)
    return _cache


def get_phone_by_id(phone_id):
    phones = load_phones()
    return next((p for p in phones if p["id"] == phone_id), None)


def get_all_brands():
    phones = load_phones()
    return sorted(set(p["brand"] for p in phones))
