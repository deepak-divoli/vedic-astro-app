# porutham.py — Kerala Dasavidha (Marriage) & General Porutham Engine

# Nakshatra attributes (0 = Ashwini ... 26 = Revati)
# Gana: 0 = Deva, 1 = Manushya, 2 = Rakshasa
NAK_GANA = [
    0, 1, 2, 1, 0, 1, 0, 0, 2,
    2, 1, 1, 0, 2, 0, 2, 0, 2,
    2, 1, 1, 0, 2, 2, 1, 1, 0
]

# Yoni Animal (0..13)
NAK_YONI = [
    0, 1, 2, 3, 3, 4, 5, 2, 5,
    6, 6, 7, 8, 9, 8, 9, 10, 10,
    4, 11, 12, 11, 13, 0, 13, 7, 1
]

# Hostile Yoni pairs
HOSTILE_YONI = {
    (7, 9), (9, 7),     # Cow - Tiger
    (1, 13), (13, 1),   # Elephant - Lion
    (0, 8), (8, 0),     # Horse - Buffalo
    (4, 10), (10, 4),   # Dog - Deer
    (5, 6), (6, 5),     # Cat - Rat
    (3, 12), (12, 3),   # Serpent - Mongoose
    (2, 11), (11, 2),   # Goat - Monkey
}

# Rajju group: 0=Paada, 1=Kati, 2=Naabhi, 3=Kantha, 4=Siro
NAK_RAJJU = [
    0, 1, 2, 3, 4, 3, 2, 1, 0,
    0, 1, 2, 3, 4, 3, 2, 1, 0,
    0, 1, 2, 3, 4, 3, 2, 1, 0
]

# Vedha (Mutually incompatible nakshatra pairs, 0-indexed)
VEDHA_PAIRS = {
    (0, 17), (17, 0),   # Ashwini - Jyeshtha
    (1, 16), (16, 1),   # Bharani - Anuradha
    (2, 15), (15, 2),   # Krittika - Vishakha
    (3, 14), (14, 3),   # Rohini - Swati
    (5, 21), (21, 5),   # Ardra - Shravana
    (6, 20), (20, 6),   # Punarvasu - Uttarashadha
    (7, 19), (19, 7),   # Pushya - Purvashadha
    (8, 18), (18, 8),   # Ashlesha - Moola
    (9, 26), (26, 9),   # Magha - Revati
    (10, 25), (25, 10), # Purvaphalguni - Uttarabhadrapada
    (11, 24), (24, 11), # Uttaraphalguni - Purvabhadrapada
    (12, 23), (23, 12), # Hasta - Shatabhisha
    (4, 13), (13, 4), (13, 22), (22, 13), (4, 22), (22, 4)
}

# Rashi Lord (0=Aries ... 11=Pisces)
RASHI_LORD = [
    "Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury",
    "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"
]

PLANET_FRIENDS = {
    "Sun": {"Moon", "Mars", "Jupiter"},
    "Moon": {"Sun", "Mercury"},
    "Mars": {"Sun", "Moon", "Jupiter"},
    "Mercury": {"Sun", "Venus"},
    "Jupiter": {"Sun", "Moon", "Mars"},
    "Venus": {"Mercury", "Saturn"},
    "Saturn": {"Mercury", "Venus"},
}

# Vashya rashis for each Bride Rashi (0..11)
VASHYA_MAP = {
    0: {4, 7},
    1: {3, 6},
    2: {5},
    3: {7, 8},
    4: {6},
    5: {2, 11},
    6: {9, 5},
    7: {3},
    8: {11},
    9: {0, 10},
    10: {0},
    11: {9},
}


def _nak_index(chart):
    if "index" in chart["birth_star"]:
        return int(chart["birth_star"]["index"]) % 27
    stars = [
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
        "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
        "Moola", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
        "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
    ]
    en = chart["birth_star"]["en"]
    for i, s in enumerate(stars):
        if s.lower().replace(" ", "") == en.lower().replace(" ", ""):
            return i
    return 0


def _rashi_index(chart):
    if "index" in chart["moon_sign"]:
        return int(chart["moon_sign"]["index"]) % 12
    rashis = [
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
    ]
    en = chart["moon_sign"]["en"]
    for i, r in enumerate(rashis):
        if r.lower() == en.lower():
            return i
    return 0


def _has_kuja_dosha(chart):
    lagna_idx = None
    mars_idx = None
    moon_idx = _rashi_index(chart)
    for idx_str, items in chart["rashi_boxes"].items():
        idx = int(idx_str)
        for p in items:
            if p["name"] == "Lagna":
                lagna_idx = idx
            elif p["name"] == "Mars":
                mars_idx = idx
    if mars_idx is None or lagna_idx is None:
        return False
    h_lagna = ((mars_idx - lagna_idx) % 12) + 1
    h_moon = ((mars_idx - moon_idx) % 12) + 1
    dosha_houses = {1, 2, 4, 7, 8, 12}
    return (h_lagna in dosha_houses) or (h_moon in dosha_houses)


def evaluate_porutham(groom_chart, bride_chart):
    g_nak = _nak_index(groom_chart)
    b_nak = _nak_index(bride_chart)
    g_rashi = _rashi_index(groom_chart)
    b_rashi = _rashi_index(bride_chart)

    nak_count = ((g_nak - b_nak) % 27) + 1
    rashi_count = ((g_rashi - b_rashi) % 12) + 1

    checks = []

    # 1. Dina Porutham
    dina_rem = nak_count % 9
    dina_ok = dina_rem in {2, 4, 6, 8, 0} or (g_nak == b_nak)
    checks.append({
        "name_en": "Dina Porutham",
        "name_ml": "ദിന പൊരുത്തം",
        "status": "Uttamam" if dina_ok else "Adhamam",
        "ok": dina_ok,
        "points": 1.0 if dina_ok else 0.0,
        "desc_en": "Promotes daily harmony, health, and longevity.",
        "desc_ml": "ദൈനംദിന സന്തോഷവും ആരോഗ്യവും ദീർഘായുസ്സും സൂചിപ്പിക്കുന്നു."
    })

    # 2. Gana Porutham
    g_gana, b_gana = NAK_GANA[g_nak], NAK_GANA[b_nak]
    if g_gana == b_gana:
        gana_status, gana_ok, gana_pts = "Uttamam", True, 1.0
    elif (b_gana == 0 and g_gana == 1) or (b_gana == 1 and g_gana == 0):
        gana_status, gana_ok, gana_pts = "Madhyamam", True, 0.5
    else:
        gana_status, gana_ok, gana_pts = "Adhamam", False, 0.0
    checks.append({
        "name_en": "Gana Porutham",
        "name_ml": "ഗണ പൊരുത്തം",
        "status": gana_status,
        "ok": gana_ok,
        "points": gana_pts,
        "desc_en": "Measures mental temperament and mutual understanding.",
        "desc_ml": "സ്വഭാവ ഗുണങ്ങളും പരസ്പര ധാരണയും വിലയിരുത്തുന്നു."
    })

    # 3. Mahendra Porutham
    mahendra_ok = nak_count in {4, 7, 10, 13, 16, 19, 22, 25}
    checks.append({
        "name_en": "Mahendra Porutham",
        "name_ml": "മഹേന്ദ്ര പൊരുത്തം",
        "status": "Uttamam" if mahendra_ok else "Adhamam",
        "ok": mahendra_ok,
        "points": 1.0 if mahendra_ok else 0.0,
        "desc_en": "Indicates family growth, children, and prosperity.",
        "desc_ml": "സന്താന സൗഭാഗ്യവും കുടുംബ അഭിവൃദ്ധിയും സൂചിപ്പിക്കുന്നു."
    })

    # 4. Sthree Deergha Porutham
    sthree_ok = nak_count > 13
    sthree_mid = 7 <= nak_count <= 13
    checks.append({
        "name_en": "Sthree Deergha",
        "name_ml": "സ്ത്രീദീർഘ പൊരുത്തം",
        "status": "Uttamam" if sthree_ok else ("Madhyamam" if sthree_mid else "Adhamam"),
        "ok": sthree_ok or sthree_mid,
        "points": 1.0 if sthree_ok else (0.5 if sthree_mid else 0.0),
        "desc_en": "Ensures long-term fortune and well-being for the bride.",
        "desc_ml": "വധുവിന്റെ ദീർഘകാല ഐശ്വര്യവും സൗഭാഗ്യവും സൂചിപ്പിക്കുന്നു."
    })

    # 5. Yoni Porutham
    gy, by = NAK_YONI[g_nak], NAK_YONI[b_nak]
    if gy == by:
        yoni_status, yoni_ok, yoni_pts = "Uttamam", True, 1.0
    elif (gy, by) in HOSTILE_YONI:
        yoni_status, yoni_ok, yoni_pts = "Adhamam", False, 0.0
    else:
        yoni_status, yoni_ok, yoni_pts = "Madhyamam", True, 0.5
    checks.append({
        "name_en": "Yoni Porutham",
        "name_ml": "യോനി പൊരുത്തം",
        "status": yoni_status,
        "ok": yoni_ok,
        "points": yoni_pts,
        "desc_en": "Reflects physical compatibility and marital affection.",
        "desc_ml": "ദാമ്പത്യ സ്നേഹവും ശാരീരിക പൊരുത്തവും സൂചിപ്പിക്കുന്നു."
    })

    # 6. Rashi Porutham
    if rashi_count in {1, 7, 9, 10, 11, 12}:
        rashi_status, rashi_ok, rashi_pts = "Uttamam", True, 1.0
    elif rashi_count in {3, 4}:
        rashi_status, rashi_ok, rashi_pts = "Madhyamam", True, 0.5
    else:
        rashi_status, rashi_ok, rashi_pts = "Adhamam", False, 0.0
    checks.append({
        "name_en": "Rashi Porutham",
        "name_ml": "രാശി പൊരുത്തം",
        "status": rashi_status,
        "ok": rashi_ok,
        "points": rashi_pts,
        "desc_en": "Evaluates emotional alignment between Moon signs.",
        "desc_ml": "ജന്മരാശികൾ തമ്മിലുള്ള മാനസിക ഐക്യം പരിശോധിക്കുന്നു."
    })

    # 7. Rashyadhipathi Porutham
    gl, bl = RASHI_LORD[g_rashi], RASHI_LORD[b_rashi]
    if gl == bl or (bl in PLANET_FRIENDS.get(gl, set()) and gl in PLANET_FRIENDS.get(bl, set())):
        lord_status, lord_ok, lord_pts = "Uttamam", True, 1.0
    elif bl in PLANET_FRIENDS.get(gl, set()) or gl in PLANET_FRIENDS.get(bl, set()):
        lord_status, lord_ok, lord_pts = "Madhyamam", True, 0.5
    else:
        lord_status, lord_ok, lord_pts = "Adhamam", False, 0.0
    checks.append({
        "name_en": "Rashyadhipathi",
        "name_ml": "രാശ്യാധിപ പൊരുത്തം",
        "status": lord_status,
        "ok": lord_ok,
        "points": lord_pts,
        "desc_en": "Checks friendship between ruling planets of both Moon signs.",
        "desc_ml": "ഇരുവരുടെയും രാശ്യാധിപന്മാർ തമ്മിലുള്ള സൗഹൃദം വിലയിരുത്തുന്നു."
    })

    # 8. Vashya Porutham
    vashya_ok = (g_rashi in VASHYA_MAP.get(b_rashi, set())) or (b_rashi in VASHYA_MAP.get(g_rashi, set())) or (g_rashi == b_rashi)
    checks.append({
        "name_en": "Vashya Porutham",
        "name_ml": "വശ്യ പൊരുത്തം",
        "status": "Uttamam" if vashya_ok else "Adhamam",
        "ok": vashya_ok,
        "points": 1.0 if vashya_ok else 0.0,
        "desc_en": "Signifies mutual attraction, warmth, and loyalty.",
        "desc_ml": "പരസ്പര ആകർഷണവും സ്നേഹബന്ധവും സൂചിപ്പിക്കുന്നു."
    })

    # 9. Rajju Porutham
    same_rajju = (NAK_RAJJU[g_nak] == NAK_RAJJU[b_nak]) and (g_nak != b_nak)
    rajju_ok = not same_rajju
    checks.append({
        "name_en": "Rajju Porutham",
        "name_ml": "രജ്ജു പൊരുത്തം",
        "status": "Uttamam" if rajju_ok else "Dosham (Same Rajju)",
        "ok": rajju_ok,
        "points": 1.0 if rajju_ok else 0.0,
        "desc_en": "Essential Kerala check for marital strength and longevity.",
        "desc_ml": "ദാമ്പത്യ ഭദ്രതയ്ക്കും ദീർഘമംഗല്യത്തിനും ഏറ്റവും പ്രധാനപ്പെട്ട പൊരുത്തം."
    })

    # 10. Vedha Porutham
    has_vedha = (g_nak, b_nak) in VEDHA_PAIRS
    vedha_ok = not has_vedha
    checks.append({
        "name_en": "Vedha Porutham",
        "name_ml": "വേധ പൊരുത്തം",
        "status": "Uttamam" if vedha_ok else "Vedha Dosham",
        "ok": vedha_ok,
        "points": 1.0 if vedha_ok else 0.0,
        "desc_en": "Confirms both birth stars are free from mutual Vedha friction.",
        "desc_ml": "നക്ഷത്രങ്ങൾ തമ്മിൽ വേധദോഷമില്ലെന്ന് ഉറപ്പാക്കുന്നു."
    })

    total_score = round(sum(c["points"] for c in checks), 1)
    matched_count = sum(1 for c in checks if c["ok"])

    g_kuja = _has_kuja_dosha(groom_chart)
    b_kuja = _has_kuja_dosha(bride_chart)
    kuja_balanced = (g_kuja == b_kuja)

    if total_score >= 6.5 and rajju_ok and vedha_ok:
        verdict_en = "Highly Compatible Match (Uttama Porutham)"
        verdict_ml = "ഉത്തമ പൊരുത്തം — വിവാഹത്തിന് അനുയോജ്യമായ ചേർച്ച"
    elif total_score >= 5.0 and rajju_ok:
        verdict_en = "Good / Acceptable Match (Madhyama Porutham)"
        verdict_ml = "മധ്യമ പൊരുത്തം — പൊതുവെ അനുയോജ്യമായ ചേർച്ച"
    else:
        verdict_en = "Needs Careful Jyotish Review (Adhama / Dosha Present)"
        verdict_ml = "അധമ പൊരുത്തം / ദോഷസാധ്യത — വിശദമായ ജാതക പരിശോധന ആവശ്യമാണ്"

    return {
        "mode": "marriage",
        "total_score": total_score,
        "max_score": 10,
        "matched_count": matched_count,
        "verdict_en": verdict_en,
        "verdict_ml": verdict_ml,
        "checks": checks,
        "kuja_dosha": {
            "groom": g_kuja,
            "bride": b_kuja,
            "balanced": kuja_balanced
        }
    }


def evaluate_general_porutham(person_a_chart, person_b_chart, context_type="general"):
    a_nak = _nak_index(person_a_chart)
    b_nak = _nak_index(person_b_chart)
    a_rashi = _rashi_index(person_a_chart)
    b_rashi = _rashi_index(person_b_chart)

    dist_a_to_b = ((b_nak - a_nak) % 27) + 1
    dist_b_to_a = ((a_nak - b_nak) % 27) + 1
    rashi_dist = ((b_rashi - a_rashi) % 12) + 1

    checks = []

    # 1. Nakshatra Flow
    rem_ab = dist_a_to_b % 9
    rem_ba = dist_b_to_a % 9
    favorable_tara = {1, 2, 4, 6, 8, 0}
    star_ok = (rem_ab in favorable_tara) and (rem_ba in favorable_tara)
    star_mid = (rem_ab in favorable_tara) or (rem_ba in favorable_tara)
    checks.append({
        "name_en": "Nakshatra Flow",
        "name_ml": "നക്ഷത്ര ചേർച്ച",
        "status": "Smooth" if star_ok else ("Moderate" if star_mid else "Needs Patience"),
        "points": 1.0 if star_ok else (0.5 if star_mid else 0.0),
        "desc_en": "Shows how naturally ideas, timing, and daily interactions flow between both stars.",
        "desc_ml": "ഇരുവരുടെയും നക്ഷത്രങ്ങൾ തമ്മിലുള്ള ആശയവിനിമയവും ദൈനംദിന ഒഴുക്കും കാണിക്കുന്നു."
    })

    # 2. Temperament (Gana)
    ga, gb = NAK_GANA[a_nak], NAK_GANA[b_nak]
    if ga == gb:
        g_status, g_pts = "Aligned", 1.0
    elif {ga, gb} == {0, 1}:
        g_status, g_pts = "Complimentary", 0.5
    else:
        g_status, g_pts = "Contrasting Styles", 0.0
    checks.append({
        "name_en": "Temperament (Gana)",
        "name_ml": "സ്വഭാവ ചേർച്ച (ഗണം)",
        "status": g_status,
        "points": g_pts,
        "desc_en": "Highlights pace, decision style, and natural energy levels.",
        "desc_ml": "തീരുമാനമെടുക്കൽ രീതിയും സ്വാഭാവിക ഊർജ്ജ നിലയും വ്യക്തമാക്കുന്നു."
    })

    # 3. Moon Sign (Rashi) Rapport
    if rashi_dist in {1, 3, 5, 7, 9, 11}:
        r_status, r_pts = "Strong Rapport", 1.0
    elif rashi_dist in {2, 4, 10, 12}:
        r_status, r_pts = "Steady", 0.5
    else:
        r_status, r_pts = "Different Wavelength", 0.0
    checks.append({
        "name_en": "Rashi Rapport",
        "name_ml": "രാശി പൊരുത്തം",
        "status": r_status,
        "points": r_pts,
        "desc_en": "Reflects emotional comfort and everyday understanding.",
        "desc_ml": "മാനസിക പൊരുത്തവും ദൈനംദിന ധാരണയും സൂചിപ്പിക്കുന്നു."
    })

    # 4. Ruler Friendship (Rashyadhipathi)
    la, lb = RASHI_LORD[a_rashi], RASHI_LORD[b_rashi]
    if la == lb or (lb in PLANET_FRIENDS.get(la, set()) and la in PLANET_FRIENDS.get(lb, set())):
        l_status, l_pts = "Supportive", 1.0
    elif lb in PLANET_FRIENDS.get(la, set()) or la in PLANET_FRIENDS.get(lb, set()):
        l_status, l_pts = "Constructive", 0.5
    else:
        l_status, l_pts = "Independent", 0.0
    checks.append({
        "name_en": "Ruler Synergy",
        "name_ml": "രാശ്യാധിപ സൗഹൃദം",
        "status": l_status,
        "points": l_pts,
        "desc_en": "Indicates how well goals and responsibilities align.",
        "desc_ml": "ലക്ഷ്യങ്ങളും ഉത്തരവാദിത്തങ്ങളും തമ്മിലുള്ള ചേർച്ച കാണിക്കുന്നു."
    })

    # 5. Yoni (Natural Instinct)
    ya, yb = NAK_YONI[a_nak], NAK_YONI[b_nak]
    if ya == yb:
        y_status, y_pts = "High Comfort", 1.0
    elif (ya, yb) in HOSTILE_YONI:
        y_status, y_pts = "Friction Prone", 0.0
    else:
        y_status, y_pts = "Balanced", 0.5
    checks.append({
        "name_en": "Natural Instinct (Yoni)",
        "name_ml": "സ്വാഭാവിക പൊരുത്തം (യോനി)",
        "status": y_status,
        "points": y_pts,
        "desc_en": "Captures instinctive ease and stress response together.",
        "desc_ml": "സമ്മർദ്ദഘട്ടങ്ങളിലും സാധാരണ സാഹചര്യങ്ങളിലുമുള്ള സ്വാഭാവിക ചേർച്ച."
    })

    # 6. Vedha (Friction Check)
    no_vedha = (a_nak, b_nak) not in VEDHA_PAIRS
    checks.append({
        "name_en": "Friction Check (Vedha)",
        "name_ml": "തടസ്സ പരിശോധന (വേധ)",
        "status": "Clear" if no_vedha else "Occasional Clash",
        "points": 1.0 if no_vedha else 0.0,
        "desc_en": "Flags if two stars tend to pull in opposite directions during joint efforts.",
        "desc_ml": "കൂട്ടായ പ്രവർത്തനങ്ങളിൽ പരസ്പര വലിച്ചുകയറ്റം ഉണ്ടാകാമോ എന്ന് പരിശോധിക്കുന്നു."
    })

    total_score = round(sum(c["points"] for c in checks), 1)
    max_score = float(len(checks))

    if total_score >= 4.0:
        verdict_en = "Strong General Compatibility"
        verdict_ml = "മികച്ച പൊതുവായ ചേർച്ച — സഹകരണത്തിന് അനുകൂലം"
        tip_en = "Clear roles and open communication will help you build strong momentum together."
        tip_ml = "വ്യക്തമായ ചുമതലകളും തുറന്ന ആശയവിനിമയവും മികച്ച മുന്നേറ്റം നൽകും."
    elif total_score >= 2.5:
        verdict_en = "Balanced Compatibility with Complementary Strengths"
        verdict_ml = "മിതമായ ചേർച്ച — പരസ്പര പൂരക ഗുണങ്ങളുള്ള ബന്ധം"
        tip_en = "Divide tasks by each person's natural strengths rather than forcing identical approaches."
        tip_ml = "ഒരേ രീതി പിന്തുടരുന്നതിനേക്കാൾ ഓരോരുത്തരുടെയും കഴിവിനനുസരിച്ച് ചുമതലകൾ വീതിക്കുക."
    else:
        verdict_en = "Different Styles — Structure & Clarity Recommended"
        verdict_ml = "വ്യത്യസ്ത ശൈലികൾ — വ്യക്തമായ ആസൂത്രണം ആവശ്യമാണ്"
        tip_en = "Set clear expectations upfront so differing pace or priorities do not create friction."
        tip_ml = "തുടക്കത്തിലേ വ്യക്തമായ ധാരണകൾ ഉണ്ടാക്കുന്നത് തെറ്റിദ്ധാരണകൾ ഒഴിവാക്കും."

    return {
        "mode": "general",
        "context": context_type,
        "total_score": total_score,
        "max_score": max_score,
        "verdict_en": verdict_en,
        "verdict_ml": verdict_ml,
        "tip_en": tip_en,
        "tip_ml": tip_ml,
        "checks": checks
    }
