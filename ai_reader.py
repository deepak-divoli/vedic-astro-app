import os
import json
from google import genai

MODEL_NAME = "gemini-2.5-flash"


def _get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing in your .env file.")
    return genai.Client(api_key=api_key)


def generate_deep_reading(chart: dict, lang: str = "en") -> str:
    client = _get_client()
    lang_instruction = (
        "Write the entire response in natural, warm, everyday Malayalam (മലയാളം). Avoid heavy Sanskrit/astrological jargon."
        if lang == "ml"
        else "Write the entire response in warm, clear, everyday English. Avoid heavy astrological jargon."
    )

    summary = {
        "birth_star": chart["birth_star"],
        "moon_sign": chart["moon_sign"]["en"],
        "lagna_sign": chart["lagna_sign"]["en"],
        "current_phase": chart["current_phase"],
        "planets": {
            k: {"sign": v["rashi_en"], "house": v["house"], "dignity": v["dignity"]}
            for k, v in chart["planets"].items() if k != "Lagna"
        }
    }

    prompt = f"""
You are a compassionate, practical Kerala Vedic life advisor.
{lang_instruction}

Based on this birth chart data:
{json.dumps(summary, ensure_ascii=False)}

Give a clear, well-structured, practical life reading covering:
1. Core Personality & Natural Strengths
2. Cash, Savings & Financial Growth
3. Job, Career & Business Direction
4. Love, Marriage & Family Harmony
5. Vehicles, Home & Property
6. Next 2 Years Outlook & 3 Practical Everyday Tips

Keep the tone encouraging, grounded, and easy for anyone to understand.
"""
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text


def ask_question(chart: dict, question: str, lang: str = "en") -> str:
    client = _get_client()
    lang_instruction = (
        "Answer in natural, everyday Malayalam (മലയാളം) without heavy astrological jargon."
        if lang == "ml"
        else "Answer in clear, warm, everyday English without heavy astrological jargon."
    )

    prompt = f"""
You are a helpful Kerala Vedic life advisor.
{lang_instruction}

User's chart summary:
- Birth Star: {chart['birth_star']['en']} (Pada {chart['birth_star']['pada']})
- Moon Sign: {chart['moon_sign']['en']}
- Rising Sign (Lagna): {chart['lagna_sign']['en']}
- Current Phase: {chart['current_phase']['maha']} / {chart['current_phase']['antar']} (until {chart['current_phase']['antar_end']})

User's question: "{question}"

Give a thoughtful, practical, and balanced answer in 2-3 short paragraphs.
"""
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text