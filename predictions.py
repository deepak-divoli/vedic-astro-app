LUCKY_BY_LAGNA = {
    0: {"color_en": "Red, Coral, Gold", "color_ml": "ചുവപ്പ്, സ്വർണ്ണ നിറം", "day_en": "Tuesday, Sunday", "day_ml": "ചൊവ്വ, ഞായർ", "num": "9, 1, 3"},
    1: {"color_en": "White, Light Blue, Green", "color_ml": "വെള്ള, ഇളം നീല, പച്ച", "day_en": "Friday, Wednesday", "day_ml": "വെള്ളി, ബുധൻ", "num": "6, 5, 8"},
    2: {"color_en": "Green, Yellow, Cream", "color_ml": "പച്ച, മഞ്ഞ, ക്രീം", "day_en": "Wednesday, Friday", "day_ml": "ബുധൻ, വെള്ളി", "num": "5, 6, 3"},
    3: {"color_en": "White, Pearl, Soft Red", "color_ml": "വെള്ള, ഇളം ചുവപ്പ്", "day_en": "Monday, Tuesday", "day_ml": "തിങ്കൾ, ചൊവ്വ", "num": "2, 9, 1"},
    4: {"color_en": "Orange, Gold, Red", "color_ml": "ഓറഞ്ച്, സ്വർണ്ണ നിറം, ചുവപ്പ്", "day_en": "Sunday, Tuesday", "day_ml": "ഞായർ, ചൊവ്വ", "num": "1, 9, 3"},
    5: {"color_en": "Emerald Green, White", "color_ml": "പച്ച, വെള്ള", "day_en": "Wednesday, Friday", "day_ml": "ബുധൻ, വെള്ളി", "num": "5, 6, 4"},
    6: {"color_en": "White, Sky Blue, Pink", "color_ml": "വെള്ള, ആകാശനീല, പിങ്ക്", "day_en": "Friday, Saturday", "day_ml": "വെള്ളി, ശനി", "num": "6, 8, 5"},
    7: {"color_en": "Maroon, Yellow, White", "color_ml": "മെറൂൺ, മഞ്ഞ, വെള്ള", "day_en": "Tuesday, Thursday", "day_ml": "ചൊവ്വ, വ്യാഴം", "num": "9, 3, 2"},
    8: {"color_en": "Yellow, Saffron, Orange", "color_ml": "മഞ്ഞ, കാവി, ഓറഞ്ച്", "day_en": "Thursday, Sunday", "day_ml": "വ്യാഴം, ഞായർ", "num": "3, 1, 9"},
    9: {"color_en": "Navy Blue, Black, Green", "color_ml": "നീല, കറുപ്പ്, പച്ച", "day_en": "Saturday, Friday", "day_ml": "ശനി, വെള്ളി", "num": "8, 6, 5"},
    10: {"color_en": "Blue, Violet, White", "color_ml": "നീല, വയലറ്റ്, വെള്ള", "day_en": "Saturday, Friday", "day_ml": "ശനി, വെള്ളി", "num": "8, 6, 5"},
    11: {"color_en": "Yellow, Cream, Coral", "color_ml": "മഞ്ഞ, ക്രീം, ഇളം ചുവപ്പ്", "day_en": "Thursday, Tuesday", "day_ml": "വ്യാഴം, ചൊവ്വ", "num": "3, 9, 2"},
}


def _score_planet(p: dict, good_houses: list) -> int:
    score = 3
    if p["dignity"] in ("Exalted", "Own Sign"):
        score += 1
    elif p["dignity"] == "Debilitated":
        score -= 1
    if p["house"] in good_houses:
        score += 1
    return max(2, min(5, score))


def build_predictions(chart: dict) -> dict:
    p = chart["planets"]
    lagna_idx = chart["lagna_sign"]["id"]
    lucky = LUCKY_BY_LAGNA[lagna_idx]
    cur = chart["current_phase"]

    cash_score = _score_planet(p["Jupiter"], [1, 2, 5, 9, 11])
    job_score = _score_planet(p["Saturn"], [1, 3, 6, 10, 11])
    love_score = _score_planet(p["Venus"], [1, 2, 4, 5, 7, 11])
    home_score = _score_planet(p["Mars"], [3, 4, 6, 10, 11])
    health_score = _score_planet(p["Sun"], [1, 3, 5, 9, 10, 11])
    edu_score = _score_planet(p["Mercury"], [1, 2, 4, 5, 9, 10])
    travel_score = _score_planet(p["Moon"], [1, 3, 4, 7, 9, 12])
    now_score = 4 if cur["maha"] in ("Venus", "Jupiter", "Mercury", "Moon") else 3

    cards = [
        {
            "key": "cash",
            "icon": "💰",
            "score": cash_score,
            "title_en": "Cash, Savings & Wealth",
            "title_ml": "പണവും സാമ്പത്തിക വളർച്ചയും",
            "overview_en": "Your chart shows steady earning capacity that grows stronger with planning and patience. Long-term savings and disciplined investments work far better for you than quick, risky bets.",
            "overview_ml": "നിങ്ങളുടെ ജാതകപ്രകാരം കൃത്യമായ പ്ലാനിംഗിലൂടെ സാമ്പത്തിക വളർച്ച നേടാൻ സാധിക്കും. പെട്ടെന്നുള്ള റിസ്ക് ഉള്ള കാര്യങ്ങളേക്കാൾ ദീർഘകാല നിക്ഷേപങ്ങളാണ് നിങ്ങൾക്ക് കൂടുതൽ ഗുണം ചെയ്യുക.",
            "advice_en": "Keep an emergency fund separate and automate monthly savings before spending.",
            "advice_ml": "എല്ലാ മാസവും വരുമാനത്തിന്റെ ഒരു ഭാഗം ആദ്യം തന്നെ സമ്പാദ്യമായി മാറ്റിവയ്ക്കുന്നത് ശീലമാക്കുക."
        },
        {
            "key": "job",
            "icon": "💼",
            "score": job_score,
            "title_en": "Job, Career & Business",
            "title_ml": "ജോലിയും ബിസിനസ്സും",
            "overview_en": "You thrive in roles where your reliability and problem-solving skills are visible. Career growth comes steadily through skill upgrades, leadership responsibility, and consistent effort.",
            "overview_ml": "നിങ്ങളുടെ കഴിവും ഉത്തരവാദിത്തബോധവും പ്രകടിപ്പിക്കാൻ കഴിയുന്ന മേഖലകളിൽ മികച്ച വളർച്ചയുണ്ടാകും. പുതിയ കാര്യങ്ങൾ പഠിക്കുന്നതും കൃത്യമായ പരിശ്രമവും വലിയ സ്ഥാനക്കയറ്റങ്ങൾ നൽകും.",
            "advice_en": "Avoid impulsive job switches; move when a role clearly improves your growth or income.",
            "advice_ml": "പെട്ടെന്നുള്ള തീരുമാനമെടുത്ത് ജോലി മാറരുത്; നല്ല വളർച്ചയും വരുമാനവും ഉറപ്പുള്ള അവസരങ്ങൾ മാത്രം തിരഞ്ഞെടുക്കുക."
        },
        {
            "key": "love",
            "icon": "❤️",
            "score": love_score,
            "title_en": "Love, Family & Marriage",
            "title_ml": "ബന്ധങ്ങളും കുടുംബജീവിതവും",
            "overview_en": "Warmth, loyalty, and emotional trust matter deeply to you. Family life stays harmonious when open communication replaces silent expectations.",
            "overview_ml": "സ്നേഹവും വിശ്വാസവുമാണ് നിങ്ങളുടെ ബന്ധങ്ങളുടെ അടിത്തറ. മനസ്സിലുള്ള കാര്യങ്ങൾ തുറന്നു സംസാരിക്കുന്നതിലൂടെ കുടുംബജീവിതത്തിൽ സന്തോഷവും സമാധാനവും നിലനിർത്താം.",
            "advice_en": "Listen patiently during disagreements and protect quality family time every week.",
            "advice_ml": "അഭിപ്രായവ്യത്യാസങ്ങൾ വരുമ്പോൾ ക്ഷമയോടെ കേൾക്കാനും കുടുംബത്തോടൊപ്പം സമയം ചെലവഴിക്കാനും ശ്രദ്ധിക്കുക."
        },
        {
            "key": "vehicles",
            "icon": "🚗",
            "score": home_score,
            "title_en": "Vehicles, Home & Property",
            "title_ml": "വാഹനവും വീടും സ്വത്തും",
            "overview_en": "Good potential for owning comfortable vehicles and building or upgrading a peaceful home. Property decisions turn favorable when paperwork and budgets are double-checked.",
            "overview_ml": "നല്ല വാഹനങ്ങളും സ്വന്തം വീടും ഭൂമിയും സ്വന്തമാക്കാനുള്ള നല്ല യോഗമുണ്ട്. വസ്തുവകകൾ വാങ്ങുമ്പോൾ രേഖകളും ബജറ്റും കൃത്യമായി പരിശോധിക്കുന്നത് നന്നായിരിക്കും.",
            "advice_en": "Maintain vehicles regularly and avoid rushing into high-EMI commitments.",
            "advice_ml": "വാഹനങ്ങൾ കൃത്യമായി പരിപാലിക്കാനും വലിയ ലോൺ ബാധ്യതകൾ എടുക്കുന്നതിന് മുൻപ് നന്നായി ആലോചിക്കാനും ശ്രദ്ധിക്കുക."
        },
        {
            "key": "health",
            "icon": "🌿",
            "score": health_score,
            "title_en": "Health, Energy & Peace of Mind",
            "title_ml": "ആരോഗ്യവും മനസ്സമാധാനവും",
            "overview_en": "Your core stamina is solid, though mental stress or irregular sleep can drain your energy faster than physical work. Simple daily routines keep you feeling fresh.",
            "overview_ml": "ശാരീരികമായി നല്ല ഊർജ്ജമുള്ള വ്യക്തിയാണ് നിങ്ങൾ. എന്നാൽ അമിതമായ ചിന്തയും ഉറക്കക്കുറവും ക്ഷീണമുണ്ടാക്കാം. കൃത്യമായ ദിനചര്യകൾ ആരോഗ്യം കാത്തുസൂക്ഷിക്കും.",
            "advice_en": "Prioritize 7–8 hours of sleep, hydration, and 30 minutes of daily walking or sports.",
            "advice_ml": "ദിവസവും 7–8 മണിക്കൂർ ഉറക്കവും 30 മിനിറ്റ് വ്യായാമവും ശീലമാക്കുന്നത് വലിയ ഉന്മേഷം നൽകും."
        },
        {
            "key": "education",
            "icon": "📚",
            "score": edu_score,
            "title_en": "Education, Skills & Mindset",
            "title_ml": "പഠനവും കഴിവുകളും",
            "overview_en": "You learn fastest through practical, hands-on experience rather than dry theory. Technical, analytical, teaching, or creative problem-solving skills suit you naturally.",
            "overview_ml": "വെറുതെ കാണാതെ പഠിക്കുന്നതിനേക്കാൾ പ്രായോഗികമായി ചെയ്ത് പഠിക്കുന്നതിലാണ് നിങ്ങൾക്ക് മിടുക്ക്. സാങ്കേതികവും ക്രിയാത്മകവുമായ കാര്യങ്ങളിൽ പെട്ടെന്ന് കഴിവ് തെളിയിക്കാൻ സാധിക്കും.",
            "advice_en": "Keep adding one high-value skill every year—it directly boosts your confidence and income.",
            "advice_ml": "എല്ലാ വർഷവും പുതിയൊരു കഴിവ് സ്വായത്തമാക്കാൻ ശ്രമിക്കുക; അത് ഭാവിയിൽ വലിയ നേട്ടങ്ങൾ നൽകും."
        },
        {
            "key": "travel",
            "icon": "✈️",
            "score": travel_score,
            "title_en": "Travel, Relocation & Lifestyle",
            "title_ml": "യാത്രകളും ജീവിതശൈലിയും",
            "overview_en": "Short getaways and work-related travel refresh your perspective and often bring useful new contacts. Opportunities away from your hometown can open new doors.",
            "overview_ml": "ചെറിയ യാത്രകളും ജോലിയുമായി ബന്ധപ്പെട്ട യാത്രകളും നിങ്ങൾക്ക് പുതിയ ഉന്മേഷവും നല്ല പരിചയങ്ങളും നൽകും. സ്വന്തം നാടിന് പുറത്തുള്ള അവസരങ്ങൾ വളർച്ചയ്ക്ക് സഹായിക്കും.",
            "advice_en": "Plan trips slightly ahead of time to avoid last-minute stress or overspending.",
            "advice_ml": "യാത്രകൾ മുൻകൂട്ടി പ്ലാൻ ചെയ്യുന്നത് അനാവശ്യ ചെലവുകളും ടെൻഷനും ഒഴിവാക്കാൻ സഹായിക്കും."
        },
        {
            "key": "current",
            "icon": "⏳",
            "score": now_score,
            "title_en": f"Current Phase ({cur['maha']} – {cur['antar']})",
            "title_ml": f"ഇപ്പോഴത്തെ സമയം ({cur['maha_ml']} – {cur['antar_ml']})",
            "overview_en": f"You are currently in the {cur['maha']} major phase (until {cur['maha_end']}) with the {cur['antar']} sub-phase active until {cur['antar_end']}. This period rewards steady action, clear priorities, and staying adaptable.",
            "overview_ml": f"ഇപ്പോൾ നിങ്ങൾക്ക് {cur['maha_ml']} ദശയും ({cur['maha_end']} വരെ) അതിൽ {cur['antar_ml']} അപഹാരവും ({cur['antar_end']} വരെ) ആണ് നടക്കുന്നത്. കൃത്യമായ ലക്ഷ്യബോധത്തോടെയും ക്ഷമയോടെയും മുന്നോട്ടു പോയാൽ നല്ല ഫലങ്ങൾ ലഭിക്കും.",
            "advice_en": "Focus on one major goal at a time over the next 12 months rather than spreading yourself thin.",
            "advice_ml": "അടുത്ത ഒരു വർഷം പല കാര്യങ്ങളിൽ ശ്രദ്ധ ചിതറിക്കാതെ ഏറ്റവും പ്രധാനപ്പെട്ട ഒന്നോ രണ്ടോ ലക്ഷ്യങ്ങളിൽ ശ്രദ്ധ കേന്ദ്രീകരിക്കുക."
        }
    ]

    return {"lucky": lucky, "cards": cards}