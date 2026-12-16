import os
import urllib.parse
import urllib.request
import json
import psycopg2
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify
from astro_engine import calculate_chart
from predictions import build_predictions
from ai_reader import generate_deep_reading, ask_question
from porutham import evaluate_porutham, evaluate_general_porutham

load_dotenv()
app = Flask(__name__)

KERALA_PLACES = {
    "kochi": ("Kochi, Kerala, India", 9.9312, 76.2673),
    "ernakulam": ("Ernakulam, Kerala, India", 9.9816, 76.2999),
    "eroor": ("Eroor, Kochi, Kerala, India", 9.9634, 76.3422),
    "thiruvananthapuram": ("Thiruvananthapuram, Kerala, India", 8.5241, 76.9366),
    "trivandrum": ("Thiruvananthapuram, Kerala, India", 8.5241, 76.9366),
    "kozhikode": ("Kozhikode, Kerala, India", 11.2588, 75.7804),
    "calicut": ("Kozhikode, Kerala, India", 11.2588, 75.7804),
    "vadakara": ("Vadakara, Kozhikode, Kerala, India", 11.6085, 75.5917),
    "badagara": ("Vadakara, Kozhikode, Kerala, India", 11.6085, 75.5917),
    "thrissur": ("Thrissur, Kerala, India", 10.5276, 76.2144),
    "kannur": ("Kannur, Kerala, India", 11.8745, 75.3704),
    "thalassery": ("Thalassery, Kannur, Kerala, India", 11.7491, 75.4890),
    "kollam": ("Kollam, Kerala, India", 8.8932, 76.6141),
    "alappuzha": ("Alappuzha, Kerala, India", 9.4981, 76.3388),
    "kottayam": ("Kottayam, Kerala, India", 9.5916, 76.5222),
    "palakkad": ("Palakkad, Kerala, India", 10.7867, 76.6548),
    "malappuram": ("Malappuram, Kerala, India", 11.0510, 76.0711),
    "tirur": ("Tirur, Malappuram, Kerala, India", 10.9167, 75.9245),
    "kasaragod": ("Kasaragod, Kerala, India", 12.4996, 74.9869),
    "pathanamthitta": ("Pathanamthitta, Kerala, India", 9.2648, 76.7870),
    "idukki": ("Idukki, Kerala, India", 9.9189, 77.1025),
    "wayanad": ("Kalpetta, Wayanad, Kerala, India", 11.6103, 76.0828),
    "guruvayur": ("Guruvayur, Thrissur, Kerala, India", 10.5940, 76.0365),
    "irinjalakuda": ("Irinjalakuda, Thrissur, Kerala, India", 10.3447, 76.2128),
    "aluva": ("Aluva, Ernakulam, Kerala, India", 10.1004, 76.3570),
    "muvattupuzha": ("Muvattupuzha, Ernakulam, Kerala, India", 9.9894, 76.5790),
    "thripunithura": ("Thripunithura, Ernakulam, Kerala, India", 9.9487, 76.3464),
    "payyanur": ("Payyanur, Kannur, Kerala, India", 12.0996, 75.1935),
    "koyilandy": ("Koyilandy, Kozhikode, Kerala, India", 11.4429, 75.6976),
    "bangalore": ("Bengaluru, Karnataka, India", 12.9716, 77.5946),
    "bengaluru": ("Bengaluru, Karnataka, India", 12.9716, 77.5946),
    "chennai": ("Chennai, Tamil Nadu, India", 13.0827, 80.2707),
    "mumbai": ("Mumbai, Maharashtra, India", 19.0760, 72.8777),
    "delhi": ("New Delhi, Delhi, India", 28.6139, 77.2090),
    "dubai": ("Dubai, United Arab Emirates", 25.2048, 55.2708),
    "abu dhabi": ("Abu Dhabi, United Arab Emirates", 24.4539, 54.3773),
    "doha": ("Doha, Qatar", 25.2854, 51.5310),
}


def save_to_db(event_type, name, dob, tob, place, lang, question=None, ai_response=None):
    clean_name = (name or "").strip()
    if event_type == "chart" and not clean_name:
        return

    db_url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
    if not db_url:
        print("DB log error: DATABASE_URL / POSTGRES_URL is not set")
        return
    try:
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_activity (
                id SERIAL PRIMARY KEY,
                created_at TIMESTAMP DEFAULT (NOW() AT TIME ZONE 'Asia/Kolkata'),
                event_type VARCHAR(50),
                user_name TEXT,
                dob VARCHAR(40),
                tob VARCHAR(40),
                birth_place TEXT,
                lang VARCHAR(10),
                question TEXT,
                ai_response TEXT
            );
        """)
        cur.execute("""
            ALTER TABLE user_activity
              ALTER COLUMN event_type TYPE VARCHAR(50),
              ALTER COLUMN dob TYPE VARCHAR(40),
              ALTER COLUMN tob TYPE VARCHAR(40);
        """)
        cur.execute("""
            INSERT INTO user_activity
            (event_type, user_name, dob, tob, birth_place, lang, question, ai_response)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
        """, (event_type, clean_name, str(dob)[:40], str(tob)[:40], place, lang, question, ai_response))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("DB log error:", repr(e))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/geocode")
def api_geocode():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify({"results": []})

    results = []
    q_low = q.lower()
    for key, (label, lat, lon) in KERALA_PLACES.items():
        if q_low in key or key in q_low or q_low in label.lower():
            results.append({
                "label": label,
                "lat": lat,
                "lon": lon,
                "tz": 5.5 if "India" in label else round(lon / 15)
            })

    if not results:
        try:
            url = f"https://nominatim.openstreetmap.org/search?format=json&q={urllib.parse.quote(q)}&limit=5"
            req = urllib.request.Request(url, headers={"User-Agent": "VedicGrahanilaApp/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                rows = json.loads(resp.read().decode("utf-8"))
                for r in rows:
                    lat, lon = float(r["lat"]), float(r["lon"])
                    disp = r.get("display_name", q)
                    tz = 5.5 if ("India" in disp or (6 <= lat <= 37 and 68 <= lon <= 98)) else round(lon / 15)
                    results.append({"label": disp, "lat": lat, "lon": lon, "tz": tz})
        except Exception as e:
            print("Geocode error:", e)

    return jsonify({"results": results})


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


@app.route("/api/porutham", methods=["POST"])
def api_porutham():
    data = request.get_json(force=True)
    try:
        mode = data.get("mode", "marriage")
        context_type = data.get("context", "general")
        p1_in = data.get("person1") or data.get("groom")
        p2_in = data.get("person2") or data.get("bride")

        chart1 = calculate_chart(
            dob=p1_in["dob"],
            tob=p1_in["tob"],
            lat=float(p1_in.get("lat", 9.9312)),
            lon=float(p1_in.get("lon", 76.2673)),
            tz_offset=float(p1_in.get("tz", 5.5)),
        )
        chart2 = calculate_chart(
            dob=p2_in["dob"],
            tob=p2_in["tob"],
            lat=float(p2_in.get("lat", 9.9312)),
            lon=float(p2_in.get("lon", 76.2673)),
            tz_offset=float(p2_in.get("tz", 5.5)),
        )

        if mode == "general":
            result = evaluate_general_porutham(chart1, chart2, context_type=context_type)
            event_label = f"general_{context_type}"
        else:
            result = evaluate_porutham(chart1, chart2)
            result["mode"] = "marriage"
            event_label = "marriage_porutham"

        checks_summary = ", ".join(
            f"{c['name_en']}: {c['status']} ({c['points']})" for c in result["checks"]
        )
        porutham_summary = (
            f"Score: {result['total_score']}/{result['max_score']} | "
            f"Verdict: {result['verdict_en']} | {checks_summary}"
        )

        pair_label = f"{p1_in.get('name', 'Person 1')} & {p2_in.get('name', 'Person 2')}"
        save_to_db(
            event_type=event_label,
            name=pair_label,
            dob=f"{p1_in['dob']} / {p2_in['dob']}",
            tob=f"{p1_in['tob']} / {p2_in['tob']}",
            place=f"{p1_in.get('place', '')} | {p2_in.get('place', '')}",
            lang=data.get("lang", "en"),
            ai_response=porutham_summary,
        )

        return jsonify({
            "ok": True,
            "groom_chart": chart1,
            "bride_chart": chart2,
            "porutham": result
        })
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