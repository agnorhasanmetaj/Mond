import math
import datetime as dt

import streamlit as st
from astral import moon
from astral.location import LocationInfo
from astral.sun import sun
import pytz


# -------------------------------------------------
# Standort-Konfiguration (kannst du ändern)
# -------------------------------------------------
# Villach, Österreich
CITY = LocationInfo(
    name="Villach",
    region="Austria",
    timezone="Europe/Vienna",
    latitude=46.6167,
    longitude=13.8500,
)


# -------------------------------------------------
# Helper: Mondphase -> Name & Icon
# -------------------------------------------------

def phase_name_and_icon(phase_value: float):
    """
    phase_value: 0..27.99 (Astral)
    Wir teilen grob in 8 Standardphasen ein.
    """
    synodic = 28.0
    fraction = (phase_value % synodic) / synodic  # 0..1

    if fraction < 0.0625 or fraction >= 0.9375:
        return "New Moon", "🌑"
    elif fraction < 0.1875:
        return "Waxing Crescent", "🌒"
    elif fraction < 0.3125:
        return "First Quarter", "🌓"
    elif fraction < 0.4375:
        return "Waxing Gibbous", "🌔"
    elif fraction < 0.5625:
        return "Full Moon", "🌕"
    elif fraction < 0.6875:
        return "Waning Gibbous", "🌖"
    elif fraction < 0.8125:
        return "Last Quarter", "🌗"
    else:
        return "Waning Crescent", "🌘"


def ideal_day_night_hours(phase_value: float):
    """
    Idealisiertes Modell:
    - 0 = New → nur Tag
    - ~7 = First Quarter → halb Tag / halb Nacht
    - ~14 = Full → nur Nacht
    - ~21 = Last Quarter → halb / halb
    """
    full_phase_age = 14.0
    phi = math.pi * (phase_value / full_phase_age)  # 0..2π

    # 0 → 0, π/2 → 0.5, π → 1, 3π/2 → 0.5, 2π → 0
    night_share = (1 - math.cos(phi)) / 2
    night_share = max(0.0, min(1.0, night_share))

    night_hours = 24 * night_share
    day_hours = 24 - night_hours
    return day_hours, night_hours


def illumination_percent(phase_value: float):
    """
    Sehr einfache Approximation der sichtbaren Beleuchtung in %.
    0 = Neumond, 14 = Vollmond.
    """
    full_phase_age = 14.0
    phi = math.pi * (phase_value / full_phase_age)
    # 0 → 0%, π → 100%, 2π → 0%
    illum = (1 - math.cos(phi)) / 2
    illum = max(0.0, min(1.0, illum))
    return illum * 100


# -------------------------------------------------
# Sunrise / Sunset / Moonrise / Moonset
# -------------------------------------------------

def get_sun_times(location: LocationInfo, date: dt.date):
    tz = pytz.timezone(location.timezone)
    s = sun(location.observer, date=date, tzinfo=tz)
    # dict enthält: sunrise, sunset, noon, dawn, dusk usw.
    return s.get("sunrise"), s.get("sunset")


def get_moon_times(location: LocationInfo, date: dt.date):
    """
    Astral hat je nach Version moonrise/moonset-Funktionen.
    Wir versuchen es und fangen Fälle ab, wo es None gibt.
    """
    tz = pytz.timezone(location.timezone)
    # moonrise / moonset können an manchen Tagen None sein
    # (z.B. Mond geht nicht auf oder nicht unter an diesem Datum)
    try:
        mr = moon.moonrise(location.observer, date=date, tzinfo=tz)
    except Exception:
        mr = None
    try:
        ms = moon.moonset(location.observer, date=date, tzinfo=tz)
    except Exception:
        ms = None

    return mr, ms


def fmt_time(t: dt.datetime | None):
    if t is None:
        return "–"
    return t.strftime("%H:%M")


# -------------------------------------------------
# Mond-Aktivitäten (typische „Mondkalender“-Infos)
# -------------------------------------------------

def moon_activity_tips(phase_name: str):
    """
    Keine harte Esoterik, eher typische Volks-/Kalender-Tipps.
    Gibt zwei Strings zurück: 'Günstig' und 'Eher vermeiden'.
    """
    phase_name_lower = phase_name.lower()

    if "new moon" in phase_name_lower:
        good = [
            "Neustart von Projekten planen",
            "Ziele setzen & reflektieren",
            "Altes mental loslassen, Detox, Ruhe"
        ]
        avoid = [
            "Überstürzte große Entscheidungen",
            "Zu viel Aktionismus ohne Plan"
        ]
    elif "waxing" in phase_name_lower and "crescent" in phase_name_lower:
        good = [
            "Neue Gewohnheiten beginnen",
            "Langfristige Trainingspläne starten",
            "Ideen sammeln, Brainstorming"
        ]
        avoid = [
            "Aufgeben nur wegen kleiner Rückschläge"
        ]
    elif "first quarter" in phase_name_lower:
        good = [
            "Konkrete Schritte setzen & dranbleiben",
            "Verhandlungen vorbereiten",
            "Teamarbeit & Abstimmung"
        ]
        avoid = [
            "Konflikte ignorieren, die nach Klarheit verlangen"
        ]
    elif "waxing gibbous" in phase_name_lower:
        good = [
            "Projekte fertig vorbereiten",
            "Präsentationen, Pitches ausfeilen",
            "Feinschliff an Konzepten"
        ]
        avoid = [
            "Alles auf den letzten Drücker komplett ändern"
        ]
    elif "full moon" in phase_name_lower:
        good = [
            "Kreative Aktivitäten, Kunst, Musik",
            "Soziale Treffen & Feiern",
            "Reflexion: Was hat der letzte Zyklus gebracht?"
        ]
        avoid = [
            "Übertreibungen (zu viel Stress, Alkohol, Drama)",
            "Unnötige Streitgespräche"
        ]
    elif "waning gibbous" in phase_name_lower:
        good = [
            "Aufräumen, Ausmisten (physisch & mental)",
            "Wissen teilen, Feedback geben",
            "Abschließen von offenen Punkten"
        ]
        avoid = [
            "Ständig neue Baustellen aufmachen"
        ]
    elif "last quarter" in phase_name_lower:
        good = [
            "Bilanz ziehen, Analysen machen",
            "Entscheiden, was du loslassen willst",
            "Routinen optimieren"
        ]
        avoid = [
            "Starres Festhalten an Dingen, die nicht mehr passen"
        ]
    elif "waning crescent" in phase_name_lower:
        good = [
            "Regeneration, Schlaf, langsamer machen",
            "Meditation, Journaling",
            "Vorbereitung auf einen neuen Zyklus"
        ]
        avoid = [
            "Dich für Ruhe/Erholung schuldig fühlen"
        ]
    else:
        good = ["Balance halten, beobachten, wie sich Dinge entwickeln"]
        avoid = ["Zu hart zu dir selbst sein"]

    return good, avoid


# -------------------------------------------------
# Streamlit App
# -------------------------------------------------

st.set_page_config(
    page_title="Moon Phase Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .big-card {
        padding: 1.5rem;
        border-radius: 1.5rem;
        background: linear-gradient(135deg,#050814,#151a30);
        border: 1px solid rgba(255,255,255,0.10);
    }
    .small-card {
        padding: 0.7rem;
        border-radius: 1rem;
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.06);
        text-align:center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌙 Moon Phase Dashboard")

# Sidebar
today = dt.date.today()
date = st.sidebar.date_input("Datum auswählen", today)
st.sidebar.write(f"📍 Standort: **{CITY.name}, {CITY.region}**")
st.sidebar.write(f"🕒 Zeitzone: **{CITY.timezone}**")

st.sidebar.markdown(
    """
    Dieses Dashboard zeigt:
    - Mondphase & Beleuchtung
    - Ideales Tag/Nacht-Verhältnis der Sichtbarkeit
    - Sonnenauf- & -untergang
    - Mondauf- & -untergang
    - Typische Aktivitäten pro Mondphase
    """
)

# Daten für gewähltes Datum
phase_today = moon.phase(date)
phase_name, phase_icon = phase_name_and_icon(phase_today)
day_hours, night_hours = ideal_day_night_hours(phase_today)
illum = illumination_percent(phase_today)

sunrise, sunset = get_sun_times(CITY, date)
moonrise, moonset = get_moon_times(CITY, date)

# Layout: oben zwei Spalten
col_main, col_side = st.columns([2.2, 1])

# ---------------------------
# Hauptkarte: Mond heute
# ---------------------------
with col_main:
    st.subheader(f"Heute – {date.isoformat()}")

    st.markdown(
        f"""
        <div class="big-card">
            <div style="display:flex;flex-direction:row;gap:1.5rem;align-items:center;justify-content:space-between;flex-wrap:wrap;">
                <div style="flex:1;min-width:220px;text-align:center;">
                    <div style="font-size:4.2rem;">{phase_icon}</div>
                    <h2 style="margin-bottom:0.4rem;">{phase_name}</h2>
                    <p style="margin:0.2rem 0;color:#ddd;">
                        Phase value: {phase_today:.2f} / 28<br/>
                        Illumination: {illum:.1f} %
                    </p>
                </div>
                <div style="flex:1;min-width:260px;">
                    <h4 style="margin-bottom:0.5rem;">Day vs. Night (idealised visibility)</h4>
                    <p style="margin:0.2rem 0;">
                        Sichtbar am <b>Tag</b>: {day_hours:4.1f} h<br/>
                        Sichtbar in der <b>Nacht</b>: {night_hours:4.1f} h
                    </p>
                    <div style="margin-top:0.8rem;height:18px;border-radius:999px;
                                background:rgba(255,255,255,0.06);overflow:hidden;">
                        <div style="height:100%;width:{day_hours/24*100:.1f}%;
                                    float:left;background:linear-gradient(90deg,#f6d365,#fda085);"></div>
                        <div style="height:100%;width:{night_hours/24*100:.1f}%;
                                    float:left;background:linear-gradient(90deg,#4b6cb7,#182848);"></div>
                    </div>
                    <p style="font-size:0.8rem;color:#aaa;margin-top:0.4rem;">
                        Modell: Neumond eher tags sichtbar, Vollmond überwiegend nachts, Halbmonde etwa halb/halb.
                    </p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------
# Seitenkarte: Auf-/Untergangszeiten
# ---------------------------
with col_side:
    st.subheader("Auf- & Untergang")

    st.markdown(
        f"""
        <div class="small-card" style="margin-bottom:0.7rem;">
            <div style="font-size:1.3rem;margin-bottom:0.3rem;">☀️ Sonne</div>
            <div>Aufgang: <b>{fmt_time(sunrise)}</b></div>
            <div>Untergang: <b>{fmt_time(sunset)}</b></div>
        </div>
        <div class="small-card">
            <div style="font-size:1.3rem;margin-bottom:0.3rem;">🌙 Mond</div>
            <div>Aufgang: <b>{fmt_time(moonrise)}</b></div>
            <div>Untergang: <b>{fmt_time(moonset)}</b></div>
            <div style="font-size:0.75rem;color:#aaa;margin-top:0.3rem;">
                Hinweis: An manchen Tagen kann der Mond in einem Kalenderdatum
                nicht „klassisch“ auf- oder untergehen (dann steht hier „–“).
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------
# Wochengrid (vorher / nachher)
# ---------------------------

st.markdown("---")


def week_strip(title, center_date, direction="past"):
    """
    direction = "past" → 7 Tage vor dem Datum
    direction = "future" → 7 Tage nach dem Datum
    """
    st.subheader(title)
    cols = st.columns(7)
    for i in range(7):
        if direction == "past":
            d = center_date - dt.timedelta(days=7 - i)
        else:
            d = center_date + dt.timedelta(days=i + 1)

        p = moon.phase(d)
        name, icon = phase_name_and_icon(p)

        with cols[i]:
            st.markdown(
                f"""
                <div class="small-card" style="margin-bottom:0.3rem;">
                    <div style="font-size:1.6rem;">{icon}</div>
                    <div style="font-size:0.75rem;">{d.strftime('%a %d')}</div>
                    <div style="font-size:0.7rem;color:#aaa;">{name}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


week_strip("Letzte 7 Tage", date, direction="past")
week_strip("Nächste 7 Tage", date, direction="future")

st.markdown("---")

# ---------------------------
# Aktivitäten / Tipps
# ---------------------------

st.subheader("Typische Aktivitäten für diese Mondphase")

good, avoid = moon_activity_tips(phase_name)

col_good, col_avoid = st.columns(2)

with col_good:
    st.markdown("**Günstig / Unterstützend**")
    for g in good:
        st.markdown(f"- ✅ {g}")

with col_avoid:
    st.markdown("**Eher vermeiden / Vorsicht**")
    for a in avoid:
        st.markdown(f"- ⚠️ {a}")

st.markdown(
    """
    <p style="font-size:0.8rem;color:#888;margin-top:0.6rem;">
    Hinweis: Diese Hinweise sind inspiriert von traditionellen Mondkalendern
    (z.B. Themen wie „Neuanfang bei Neumond“, „Kreativität bei Vollmond“,
    „Loslassen in der abnehmenden Phase“). Sie ersetzen keine wissenschaftliche
    Empfehlung, sondern dienen eher als Inspiration für Planung & Reflexion.
    </p>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")
st.markdown(
    """
    #### Hintergrund

    - Astronomische Daten (Phase, Auf-/Untergang) werden über die Python-Bibliothek
      <code>astral</code> berechnet.
    - Das Tag/Nacht-Verhältnis basiert auf einem idealisierten geometrischen Modell:
      Neumond steht näher bei der Sonne (eher tags über dem Horizont),
      Vollmond gegenüber der Sonne (eher nachts sichtbar).
    """
)
