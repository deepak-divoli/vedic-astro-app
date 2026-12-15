
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from astro_engine import calculate_chart
from predictions import build_predictions
from ai_reader import generate_deep_reading, ask_question

load_dotenv()
app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chart", methods=["POST"])
def api_chart():
    data = request.get_json(force=True)
    try:
        chart = calculate_chart(
            dob=data["dob"],
            tob=data["tob"],
            lat=float(data.get("lat", 9.9312)),
            lon=float(data.get("lon", 76.2673)),
            tz_offset=float(data.get("tz", 5.5)),
        )
        preds = build_predictions(chart)
        return jsonify({"ok": True, "chart": chart, "predictions": preds})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route("/api/ai-reading", methods=["POST"])
def api_ai_reading():
    data = request.get_json(force=True)
    try:
        text = generate_deep_reading(data["chart"], data.get("lang", "en"))
        return jsonify({"ok": True, "reading": text})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/ask", methods=["POST"])
def api_ask():
    data = request.get_json(force=True)
    try:
        answer = ask_question(data["chart"], data["question"], data.get("lang", "en"))
        return jsonify({"ok": True, "answer": answer})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)