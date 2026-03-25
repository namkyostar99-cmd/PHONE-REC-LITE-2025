import json
from flask import Flask, render_template, request, jsonify
from src.models.recommender import recommend, get_brand_list
from src.models.data_loader import load_phones, get_phone_by_id

app = Flask(__name__, template_folder="src/templates", static_folder="src/static")
load_phones()


def _parse_answers(args):
    """GET 파라미터 또는 POST JSON → answers dict"""
    # 우선순위: rank1, rank2, rank3
    priorities = []
    for rank in [1, 2, 3]:
        feat = args.get(f"rank{rank}", "").strip()
        if feat and feat != "none":
            priorities.append({"rank": rank, "feature": feat})

    # 브랜드: 복수 선택 가능 (brand_pref[] 또는 brand_pref)
    if hasattr(args, 'getlist'):
        brand_list = args.getlist("brand_pref")
    else:
        bp = args.get("brand_pref", "any")
        brand_list = bp if isinstance(bp, list) else [bp]

    return {
        "budget":     int(args.get("budget", 9_999_999)),
        "priorities": priorities if priorities else [{"rank": 1, "feature": args.get("priority", "balanced")}],
        "os_pref":    args.get("os_pref", "any"),
        "usage":      args.get("usage", "daily"),
        "brand_pref": brand_list,
    }


@app.route("/")
def index():
    return render_template("content/index.html")


@app.route("/survey")
def survey():
    return render_template("content/survey.html", brands=get_brand_list())


@app.route("/result")
def result():
    answers      = _parse_answers(request.args)
    recommended  = recommend(answers, top_n=3)
    # 템플릿에서 쓸 brand 표시용 정제 리스트
    brand_display = [b for b in answers.get("brand_pref", [])
                     if b and b.lower() != "any"]
    return render_template("content/result.html",
                           recommendations=recommended,
                           answers=answers,
                           brand_display=brand_display)


@app.route("/api/recommend", methods=["POST"])
def api_recommend():
    data    = request.get_json(force=True)
    answers = _parse_answers(data)
    return jsonify({"status": "ok", "results": recommend(answers, top_n=3)})


@app.route("/api/phones")
def api_phones():
    return jsonify(load_phones())


@app.route("/api/phone/<phone_id>")
def api_phone_detail(phone_id):
    phone = get_phone_by_id(phone_id)
    return jsonify(phone) if phone else (jsonify({"error": "not found"}), 404)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
