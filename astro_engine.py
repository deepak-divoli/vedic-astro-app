import math
from datetime import datetime, timedelta

try:
    import swisseph as swe
    HAS_SWISSEPH = True
except ImportError:
    HAS_SWISSEPH = False

RASHIS = [
    {"id": 0, "en": "Aries", "ml": "മേടം", "lord": "Mars"},
    {"id": 1, "en": "Taurus", "ml": "ഇടവം", "lord": "Venus"},
    {"id": 2, "en": "Gemini", "ml": "മിഥുനം", "lord": "Mercury"},
    {"id": 3, "en": "Cancer", "ml": "കർക്കടകം", "lord": "Moon"},
    {"id": 4, "en": "Leo", "ml": "ചിങ്ങം", "lord": "Sun"},
    {"id": 5, "en": "Virgo", "ml": "കന്നി", "lord": "Mercury"},
    {"id": 6, "en": "Libra", "ml": "തുലാം", "lord": "Venus"},
    {"id": 7, "en": "Scorpio", "ml": "വൃശ്ചികം", "lord": "Mars"},
    {"id": 8, "en": "Sagittarius", "ml": "ധനു", "lord": "Jupiter"},
    {"id": 9, "en": "Capricorn", "ml": "മകരം", "lord": "Saturn"},
    {"id": 10, "en": "Aquarius", "ml": "കുംഭം", "lord": "Saturn"},
    {"id": 11, "en": "Pisces", "ml": "മീനം", "lord": "Jupiter"},
]

NAKSHATRAS = [
    ("Ashwini", "അശ്വതി"), ("Bharani", "ഭരണി"), ("Krittika", "കാർത്തിക"),
    ("Rohini", "രോഹിണി"), ("Mrigashira", "മകയിരം"), ("Ardra", "തിരുവാതിര"),
    ("Punarvasu", "പുണർതം"), ("Pushya", "പൂയം"), ("Ashlesha", "ആയില്യം"),
    ("Magha", "മകം"), ("Purva Phalguni", "പൂരം"), ("Uttara Phalguni", "ഉത്രം"),
    ("Hasta", "അത്തം"), ("Chitra", "ചിത്തിര"), ("Swati", "ചോതി"),
    ("Vishakha", "വിശാഖം"), ("Anuradha", "അനിഴം"), ("Jyeshtha", "തൃക്കേട്ട"),
    ("Mula", "മൂലം"), ("Purva Ashadha", "പൂരാടം"), ("Uttara Ashadha", "ഉത്രാടം"),
    ("Shravana", "തിരുവോണം"), ("Dhanishta", "അവിട്ടം"), ("Shatabhisha", "ചതയം"),
    ("Purva Bhadrapada", "പൂരുരുട്ടാതി"), ("Uttara Bhadrapada", "ഉത്രട്ടാതി"), ("Revati", "രേവതി"),
]

DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
    "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17
}

PLANET_LABELS = {
    "Sun": {"en": "Sun", "ml": "സൂര്യൻ", "short_en": "Su", "short_ml": "സൂ"},
    "Moon": {"en": "Moon", "ml": "ചന്ദ്രൻ", "short_en": "Mo", "short_ml": "ച"},
    "Mars": {"en": "Mars", "ml": "ചൊവ്വ", "short_en": "Ma", "short_ml": "ചൊ"},
    "Mercury": {"en": "Mercury", "ml": "ബുധൻ", "short_en": "Me", "short_ml": "ബു"},
    "Jupiter": {"en": "Jupiter", "ml": "വ്യാഴം", "short_en": "Ju", "short_ml": "വ്യാ"},
    "Venus": {"en": "Venus", "ml": "ശുക്രൻ", "short_en": "Ve", "short_ml": "ശു"},
    "Saturn": {"en": "Saturn", "ml": "ശനി", "short_en": "Sa", "short_ml": "ശ"},
    "Rahu": {"en": "Rahu", "ml": "രാഹു", "short_en": "Ra", "short_ml": "രാ"},
    "Ketu": {"en": "Ketu", "ml": "കേതു", "short_en": "Ke", "short_ml": "കേ"},
    "Lagna": {"en": "Lagna", "ml": "ലഗ്നം", "short_en": "Lg", "short_ml": "ല"},
}

EXALTATION = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
DEBILITATION = {"Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11, "Jupiter": 9, "Venus": 5, "Saturn": 0}
OWN_SIGNS = {
    "Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
    "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]
}


def _julian_day(dt_utc: datetime) -> float:
    y, m = dt_utc.year, dt_utc.month
    d = dt_utc.day + (dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def _fallback_positions(dt_utc: datetime, lat: float, lon: float) -> dict:
    """Pure-Python Lahiri sidereal approximation if pyswisseph is not installed."""
    jd = _julian_day(dt_utc)
    d = jd - 2451545.0
    ayanamsha = 23.853 + 0.013969 * (d / 365.25)

    def norm(x):
        return x % 360.0

    # Mean longitudes & basic equation of center
    sun_m = norm(357.5291 + 0.98560028 * d)
    sun_l = norm(280.46646 + 0.98564736 * d + 1.9146 * math.sin(math.radians(sun_m)))

    moon_l = norm(218.3165 + 13.176396 * d)
    moon_m = norm(134.9634 + 13.064993 * d)
    moon_trop = norm(moon_l + 6.2886 * math.sin(math.radians(moon_m)))

    rahu_trop = norm(125.0445 - 0.05295377 * d)
    ketu_trop = norm(rahu_trop + 180.0)

    # Approximate heliocentric-to-geocentric mean longitudes
    mars_trop = norm(355.433 + 0.524033 * d + 10.69 * math.sin(math.radians(19.373 + 0.52402 * d)))
    jup_trop = norm(34.351 + 0.083091 * d + 5.55 * math.sin(math.radians(20.020 + 0.08308 * d)))
    sat_trop = norm(50.077 + 0.033459 * d + 6.40 * math.sin(math.radians(317.02 + 0.03344 * d)))
    mer_trop = norm(sun_l + 18.0 * math.sin(math.radians(252.25 + 4.09233 * d - sun_l)))
    ven_trop = norm(sun_l + 38.0 * math.sin(math.radians(181.98 + 1.60213 * d - sun_l)))

    # Ascendant (Lagna)
    gmst = norm(280.46061837 + 360.98564736629 * d)
    lst = math.radians(norm(gmst + lon))
    eps = math.radians(23.4393)
    lat_r = math.radians(lat)
    asc_trop = math.degrees(math.atan2(
        math.cos(lst),
        -(math.sin(lst) * math.cos(eps) + math.tan(lat_r) * math.sin(eps))
    ))
    asc_trop = norm(asc_trop)

    raw = {
        "Sun": sun_l, "Moon": moon_trop, "Mars": mars_trop, "Mercury": mer_trop,
        "Jupiter": jup_trop, "Venus": ven_trop, "Saturn": sat_trop,
        "Rahu": rahu_trop, "Ketu": ketu_trop, "Lagna": asc_trop
    }
    return {k: {"lon": norm(v - ayanamsha), "retro": False} for k, v in raw.items()}


def _swisseph_positions(dt_utc: datetime, lat: float, lon: float) -> dict:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    hour_dec = dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0
    jd = swe.julday(dt_utc.year, dt_utc.month, dt_utc.day, hour_dec)
    flags = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED

    body_map = {
        "Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
        "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS, "Saturn": swe.SATURN, "Rahu": swe.MEAN_NODE
    }

    positions = {}
    for name, body_id in body_map.items():
        res, _ = swe.calc_ut(jd, body_id, flags)
        positions[name] = {
            "lon": res[0] % 360.0,
            "retro": res[3] < 0 if name not in ("Sun", "Moon", "Rahu") else False
        }

    positions["Ketu"] = {
        "lon": (positions["Rahu"]["lon"] + 180.0) % 360.0,
        "retro": False
    }

    _, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)
    positions["Lagna"] = {"lon": ascmc[0] % 360.0, "retro": False}
    return positions


def _get_dignity(planet: str, rashi_idx: int) -> str:
    if EXALTATION.get(planet) == rashi_idx:
        return "Exalted"
    if DEBILITATION.get(planet) == rashi_idx:
        return "Debilitated"
    if rashi_idx in OWN_SIGNS.get(planet, []):
        return "Own Sign"
    return "Neutral"


def _compute_vimshottari(birth_dt: datetime, moon_lon: float) -> list:
    nak_span = 360.0 / 27.0
    nak_idx = int(moon_lon / nak_span)
    elapsed_frac = (moon_lon % nak_span) / nak_span
    start_lord_idx = nak_idx % 9

    first_lord = DASHA_ORDER[start_lord_idx]
    first_full_days = DASHA_YEARS[first_lord] * 365.2425
    maha_cursor = birth_dt - timedelta(days=elapsed_frac * first_full_days)

    now = datetime.now()
    timeline = []

    for i in range(9):
        lord = DASHA_ORDER[(start_lord_idx + i) % 9]
        maha_years = DASHA_YEARS[lord]
        maha_start = maha_cursor
        maha_end = maha_start + timedelta(days=maha_years * 365.2425)

        # Build Antardashas (sub-periods)
        antars = []
        sub_cursor = maha_start
        lord_pos = DASHA_ORDER.index(lord)
        for j in range(9):
            sub_lord = DASHA_ORDER[(lord_pos + j) % 9]
            sub_days = (maha_years * DASHA_YEARS[sub_lord] / 120.0) * 365.2425
            sub_end = sub_cursor + timedelta(days=sub_days)
            if sub_end > birth_dt:
                antars.append({
                    "lord": sub_lord,
                    "lord_ml": PLANET_LABELS[sub_lord]["ml"],
                    "start": max(sub_cursor, birth_dt).strftime("%Y-%m-%d"),
                    "end": sub_end.strftime("%Y-%m-%d"),
                    "is_current": max(sub_cursor, birth_dt) <= now <= sub_end
                })
            sub_cursor = sub_end

        display_start = max(maha_start, birth_dt)
        timeline.append({
            "lord": lord,
            "lord_ml": PLANET_LABELS[lord]["ml"],
            "years": maha_years,
            "start": display_start.strftime("%Y-%m-%d"),
            "end": maha_end.strftime("%Y-%m-%d"),
            "is_current": display_start <= now <= maha_end,
            "antardashas": antars
        })
        maha_cursor = maha_end

    return timeline


def calculate_chart(dob: str, tob: str, lat: float, lon: float, tz_offset: float = 5.5) -> dict:
    """Calculate full Vedic chart, Rashi, Navamsha, Nakshatra, and Vimshottari Dasha."""
    birth_local = datetime.strptime(f"{dob} {tob}", "%Y-%m-%d %H:%M")
    birth_utc = birth_local - timedelta(hours=tz_offset)

    raw_pos = _swisseph_positions(birth_utc, lat, lon) if HAS_SWISSEPH else _fallback_positions(birth_utc, lat, lon)
    lagna_rashi = int(raw_pos["Lagna"]["lon"] // 30)

    planets = {}
    rashi_boxes = {i: [] for i in range(12)}
    navamsha_boxes = {i: [] for i in range(12)}

    for name, data in raw_pos.items():
        deg = data["lon"]
        rashi_idx = int(deg // 30)
        deg_in_sign = round(deg % 30, 2)
        nav_idx = int((deg * 9) // 30) % 12
        nak_idx = int(deg // (360.0 / 27.0))
        pada = int((deg % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
        house = ((rashi_idx - lagna_rashi) % 12) + 1
        dignity = _get_dignity(name, rashi_idx) if name != "Lagna" else "Ascendant"

        info = {
            "name": name,
            "ml": PLANET_LABELS[name]["ml"],
            "short_en": PLANET_LABELS[name]["short_en"],
            "short_ml": PLANET_LABELS[name]["short_ml"],
            "longitude": round(deg, 2),
            "degree_in_sign": deg_in_sign,
            "rashi_idx": rashi_idx,
            "rashi_en": RASHIS[rashi_idx]["en"],
            "rashi_ml": RASHIS[rashi_idx]["ml"],
            "navamsha_idx": nav_idx,
            "navamsha_en": RASHIS[nav_idx]["en"],
            "navamsha_ml": RASHIS[nav_idx]["ml"],
            "nakshatra_en": NAKSHATRAS[nak_idx][0],
            "nakshatra_ml": NAKSHATRAS[nak_idx][1],
            "pada": pada,
            "house": house,
            "dignity": dignity,
            "retro": data["retro"],
        }
        planets[name] = info
        rashi_boxes[rashi_idx].append(info)
        navamsha_boxes[nav_idx].append(info)

    dashas = _compute_vimshottari(birth_local, raw_pos["Moon"]["lon"])
    current_dasha = next((d for d in dashas if d["is_current"]), dashas[0])
    current_antar = next((a for a in current_dasha["antardashas"] if a["is_current"]), current_dasha["antardashas"][0])

    return {
        "engine": "Swiss Ephemeris (Lahiri)" if HAS_SWISSEPH else "Standard Sidereal Fallback (Lahiri)",
        "birth": {"dob": dob, "tob": tob, "lat": lat, "lon": lon, "tz": tz_offset},
        "moon_sign": RASHIS[planets["Moon"]["rashi_idx"]],
        "lagna_sign": RASHIS[lagna_rashi],
        "birth_star": {
            "en": planets["Moon"]["nakshatra_en"],
            "ml": planets["Moon"]["nakshatra_ml"],
            "pada": planets["Moon"]["pada"],
        },
        "planets": planets,
        "rashi_boxes": rashi_boxes,
        "navamsha_boxes": navamsha_boxes,
        "dashas": dashas,
        "current_phase": {
            "maha": current_dasha["lord"],
            "maha_ml": current_dasha["lord_ml"],
            "maha_end": current_dasha["end"],
            "antar": current_antar["lord"],
            "antar_ml": current_antar["lord_ml"],
            "antar_end": current_antar["end"],
        }
    }