import os
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from astro_engine import calculate_chart
from predictions import build_predictions
from ai_reader import generate_deep_reading, ask_question

load_dotenv()
app = Flask(__name__)


def save_to_db(event_type, name, dob, tob, place, lang, question=None, ai_response=None):
    db_url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
    if not db_url:
        return  # Skips silently when running locally without a DB URL
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_activity (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                event_type VARCHAR(30),
                user_name TEXT,
                dob VARCHAR(20),
                tob VARCHAR(20),
                birth_place TEXT,
                lang VARCHAR(10),
                question TEXT,
                ai_response TEXT
            );
        """)
        cur.execute("""
            INSERT INTO user_activity
            (event_type, user_name, dob, tob, birth_place, lang, question, ai_response)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (event_type, name, dob, tob, place, lang, question, ai_response))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("DB log error:", e)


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
        save_to_db(
            event_type="chart",
            name=data.get("name", ""),
            dob=data["dob"],
            tob=data["tob"],
            place=data.get("place", ""),
            lang=data.get("lang", "en"),
        )
        return jsonify({"ok": True, "chart": chart, "predictions": preds})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 400


@app.route("/api/ai-reading", methods=["POST"])
def api_ai_reading():
    data = request.get_json(force=True)
    try:
        text = generate_deep_reading(data["chart"], data.get("lang", "en"))
        birth = data.get("chart", {}).get("birth", {})
        save_to_db(
            event_type="ai_reading",
            name=data.get("name", ""),
            dob=birth.get("dob", ""),
            tob=birth.get("tob", ""),
            place=data.get("place", ""),
            lang=data.get("lang", "en"),
            ai_response=text,
        )
        return jsonify({"ok": True, "reading": text})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/ask", methods=["POST"])
def api_ask():
    data = request.get_json(force=True)
    try:
        answer = ask_question(data["chart"], data["question"], data.get("lang", "en"))
        birth = data.get("chart", {}).get("birth", {})
        save_to_db(
            event_type="ask_question",
            name=data.get("name", ""),
            dob=birth.get("dob", ""),
            tob=birth.get("tob", ""),
            place=data.get("place", ""),
            lang=data.get("lang", "en"),
            question=data["question"],
            ai_response=answer,
        )
        return jsonify({"ok": True, "answer": answer})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)