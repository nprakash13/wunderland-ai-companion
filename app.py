import streamlit as st
import pandas as pd
import random
from datetime import datetime, timedelta

# Optional Gemini integration (falls back gracefully to smart simulated responses)
try:
    from google import genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

# ---------------------------------------------------------------------------
# Page Config & Custom Wunderland Theme
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Wunderland AI Companion",
    page_icon="🚂",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #8B1E24 0%, #B8332A 60%, #D97706 100%);
        padding: 1.2rem 1.6rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .main-header h1 { margin: 0; font-size: 1.9rem; color: white; }
    .main-header p { margin: 0.25rem 0 0 0; opacity: 0.92; font-size: 0.95rem; }
    .card {
        background-color: #FFFDF8;
        border: 1px solid #E8DFC8;
        border-left: 5px solid #B8332A;
        padding: 1rem 1.2rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        color: #1F2937;
    }
    .metric-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .badge-low { background: #DCFCE7; color: #166534; }
    .badge-med { background: #FEF9C3; color: #854D0E; }
    .badge-high { background: #FEE2E2; color: #991B1B; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helper: Gemini or Fallback Response
# ---------------------------------------------------------------------------
def generate_ai_text(prompt: str, fallback: str) -> str:
    api_key = st.secrets.get("GEMINI_API_KEY", None) if hasattr(st, "secrets") else None
    if HAS_GENAI and api_key:
        try:
            client = genai.Client(api_key=api_key)
            resp = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            if resp and resp.text:
                return resp.text
        except Exception:
            pass
    return fallback

# ---------------------------------------------------------------------------
# Static Data Grounded in Miniatur Wunderland Sections
# ---------------------------------------------------------------------------
SECTIONS = {
    "Knuffingen Airport": {
        "area": "150 m²",
        "crowd": 88,
        "clue_en": "Spot the tiny fire brigade trucks waiting near the runway and see if a space shuttle or unusual aircraft is preparing for landing!",
        "clue_de": "Halte Ausschau nach den winzigen Feuerwehrfahrzeugen an der Landebahn – vielleicht landet gleich ein Space Shuttle!",
        "fact_en": "Features 1,000 m of track, 52 planes, ~500 flights/day, 2,465 airfield LEDs, and over 50,000 program lines running realistic take-offs.",
        "fact_de": "Mit 1.000 m Gleislänge, 52 Flugzeugen, ~500 Flügen/Tag, 2.465 LEDs und über 50.000 Programmzeilen für realistische Starts.",
        "button_en": "Trigger Runway Emergency Fire Brigade",
        "button_de": "Feuerwehr-Einsatz auf der Startbahn auslösen",
        "dispatch_en": "KNUFFINGEN TOWER → UNIT 4: Attention all units, miniature luggage cart escaped near Gate B2. Deploy flashing beacons and escort back before next takeoff!",
        "dispatch_de": "TOWER KNUFFINGEN → EINHEIT 4: Achtung, ein Miniatur-Gepäckwagen hat sich bei Gate B2 selbstständig gemacht. Blaulicht an und sofort zurückbegleiten!",
    },
    "Knuffingen": {
        "area": "120 m²",
        "crowd": 64,
        "clue_en": "Look closely at the parked cars and the castle hill—there are quirky everyday emergencies popping up every few minutes.",
        "clue_de": "Schau genau auf die Straßen und den Burghügel – alle paar Minuten passiert hier ein witziger Miniatur-Einsatz.",
        "fact_en": "Famous for its Carsystem network where autonomous vehicles drive on hidden magnetic wires and automatically return to charging stations.",
        "fact_de": "Berühmt für das Carsystem, bei dem Fahrzeuge selbstständig über Magnetdrähte fahren und automatisch zum Laden zurückkehren.",
        "button_en": "Trigger Fire Station Alarm",
        "button_de": "Feuerwachen-Alarm auslösen",
        "dispatch_en": "KNUFFINGEN DISPATCH: Simulated chocolate-truck fender bender on Alpine Pass. Ladder truck and ambulance rolling out—lights active!",
        "dispatch_de": "LEITSTELLE KNUFFINGEN: Simulierter Schokoladenlaster-Stau am Alpenpass. Drehleiter und Rettungswagen rücken mit Blaulicht aus!",
    },
    "Hamburg": {
        "area": "200 m²",
        "crowd": 79,
        "clue_en": "Find the Elbphilharmonie and listen carefully—also spot the colorful anniversary S-Bahn weaving past the harbor!",
        "clue_de": "Suche die Elbphilharmonie und achte auf die bunte Jubiläums-S-Bahn, die am Hafen vorbeifährt!",
        "fact_en": "The largest city section in Wunderland, blending landmarks like the Elbphilharmonie, HafenCity, and detailed harbor traffic.",
        "fact_de": "Der größte Stadtabschnitt im Wunderland mit Elbphilharmonie, HafenCity und detailliertem Hafenbetrieb.",
        "button_en": "Open Elbphilharmonie Concert Stage",
        "button_de": "Elbphilharmonie-Konzertbühne öffnen",
        "dispatch_en": "HAMBURG HARBOR CONTROL: Tugboats standing by as the evening cruise liner departs. Elbphilharmonie facade opening sequence ready!",
        "dispatch_de": "HAFENKONTROLLE HAMBURG: Schlepper stehen für das Auslaufen des Kreuzfahrtschiffs bereit. Elbphilharmonie-Fassade öffnet sich!",
    },
    "Switzerland": {
        "area": "250 m²",
        "crowd": 52,
        "clue_en": "Peer high into the Swiss Alps—can you spot the DJ concert attended by miniature cows?",
        "clue_de": "Schau hoch in die Schweizer Alpen – entdeckst du das DJ-Konzert mitten unter Kühen?",
        "fact_en": "Spans two floor levels with an indoor mountain climb requiring heavy steel framing and complex multi-tier helix tracks.",
        "fact_de": "Erstreckt sich über zwei Etagen mit einem riesigen Gebirgsaufbau und komplexen Gleiswendeln im Inneren.",
        "button_en": "Start Chocolate Factory Conveyor",
        "button_de": "Schokoladenfabrik starten",
        "dispatch_en": "SWISS RAIL OPS: Matterhorn Express on schedule. Alpine DJ stage and chocolate factory push-button action activated.",
        "dispatch_de": "SCHWEIZ LEITSTELLE: Matterhorn-Express pünktlich. Alpen-DJ-Bühne und Schokoladenfabrik wurden per Knopfdruck gestartet.",
    },
    "Monaco & Provence": {
        "area": "70 m²",
        "crowd": 71,
        "clue_en": "Watch the Formula 1 cars zipping around the tight hairpin—look out for the tiny spectators cheering from yacht decks.",
        "clue_de": "Beobachte die Formel-1-Wagen in der Haarnadelkurve und die winzigen Fans auf den Yachten.",
        "fact_en": "Uses high-precision hidden electromagnetic drive tracks to simulate realistic overtaking and dynamic racing lines.",
        "fact_de": "Nutzt hochpräzise versteckte Magnetantriebe, um realistische Überholmanöver und Rennlinien zu simulieren.",
        "button_en": "Drop Formula 1 Race Start Lights",
        "button_de": "Formel-1-Startampel auslösen",
        "dispatch_en": "MONACO RACE CONTROL: Lights out and away we go! Track sensors green, marina lighting shifting to dusk mode.",
        "dispatch_de": "MONACO RENNKONTROLLE: Ampeln aus und Start! Streckensensoren auf Grün, Hafenbeleuchtung wechselt in den Abendmodus.",
    },
    "Rainforest & Atacama": {
        "area": "New Wing",
        "crowd": 43,
        "clue_en": "Check the transition from lush green canopies to the arid desert tracks where test trains make their loops.",
        "clue_de": "Achte auf den Übergang vom dichten Regenwald zu den trockenen Gleisen der Atacama-Wüste.",
        "fact_en": "Built in Argentina and shipped to Hamburg in four sea containers, expanding Wunderland's South America cosmos.",
        "fact_de": "In Argentinien gebaut und in vier Seecontainern nach Hamburg verschifft, als Erweiterung der Südamerika-Welt.",
        "button_en": "Trigger Tropical Rain Shower Cycle",
        "button_de": "Tropischen Regenschauer auslösen",
        "dispatch_en": "SOUTH AMERICA OPS: Track test loop clear in Atacama sector. Ambient lighting transitioning to golden desert sunset.",
        "dispatch_de": "SÜDAMERIKA LEITSTELLE: Teststrecke im Sektor Atacama frei. Lichtstimmung wechselt auf Wüstensonnenuntergang.",
    },
}

# ---------------------------------------------------------------------------
# Sidebar Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Settings / Einstellungen")
    lang = st.radio("Language / Sprache", ["English", "Deutsch"], horizontal=True)
    is_de = lang == "Deutsch"

    mode = st.radio(
        "Display Mode" if not is_de else "Anzeigemodus",
        ["Visitor Mode" if not is_de else "Besuchermodus", "Operator Control Room" if not is_de else "Leitstellen-Modus"],
    )
    is_operator = mode in ["Operator Control Room", "Leitstellen-Modus"]

    st.divider()
    st.caption(
        "🔌 **Tech Stack Note:** Powered by Python + Streamlit. "
        "Add `GEMINI_API_KEY` in `.streamlit/secrets.toml` to enable live Gemini 2.5 Flash generation; "
        "otherwise runs smoothly on built-in Wunderland simulation data."
    )
    st.caption("Built as a live AI digitalization prototype for Miniatur Wunderland Hamburg.")

# ---------------------------------------------------------------------------
# Header Banner
# ---------------------------------------------------------------------------
title = "Miniatur Wunderland — AI Digital Companion" if not is_de else "Miniatur Wunderland — KI-Begleiter & Leitstelle"
subtitle = (
    "Unifying visitor storytelling, push-button magic, control-room AI, and smart crowd flow."
    if not is_de
    else "Besucher-Storytelling, Knopfdruck-Aktionen, Leitstellen-KI und intelligente Besucherlenkung vereint."
)
st.markdown(f'<div class="main-header"><h1>🚂 {title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Main Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "🔍 1. Storyteller & Push-Buttons" if not is_de else "🔍 1. Storyteller & Knopfdruck",
    "🎛️ 2. Mini-Control Room AI" if not is_de else "🎛️ 2. Leitstellen-KI",
    "🗺️ 3. Smart Crowd & Route" if not is_de else "🗺️ 3. Besucherfluss & Route",
])

# ============================= TAB 1: STORYTELLER ===========================
with tab1:
    c1, c2 = st.columns([1.1, 1])
    with c1:
        section_name = st.selectbox(
            "Where are you standing?" if not is_de else "In welchem Abschnitt stehst du?",
            list(SECTIONS.keys()),
        )
        persona = st.selectbox(
            "Choose your guide persona" if not is_de else "Wähle deinen Guide-Stil",
            ["Kid Detective (Fun & Short)", "Engineering Nerd (Tech Specs)", "Casual Visitor (Highlights)"]
            if not is_de
            else ["Kinder-Detektiv (Kurz & Witzig)", "Technik-Nerd (Fakten & Software)", "Entspannt (Highlights)"],
        )

        sec = SECTIONS[section_name]
        if st.button("✨ Generate Treasure-Hunt Clue" if not is_de else "✨ Such-Tipp generieren", type="primary"):
            fallback = (
                f"**{section_name} ({sec['area']})**\n\n"
                f"• **Spot this:** {sec['clue_de'] if is_de else sec['clue_en']}\n\n"
                f"• **Behind the scenes:** {sec['fact_de'] if is_de else sec['fact_en']}"
            )
            prompt = (
                f"You are a concise, joyful museum guide inside Miniatur Wunderland Hamburg. "
                f"Write in {'German' if is_de else 'English'}. Audience style: {persona}. "
                f"Section: {section_name}. Give 1 playful 30-second treasure-hunt clue based on: "
                f"{sec['clue_en']} and 1 crisp engineering fact based on: {sec['fact_en']}. "
                f"Keep it under 80 words so the visitor looks back at the models quickly!"
            )
            st.session_state["story_out"] = generate_ai_text(prompt, fallback)

        if "story_out" in st.session_state:
            st.markdown(f'<div class="card">{st.session_state["story_out"]}</div>', unsafe_allow_html=True)

    with c2:
        st.subheader("🔘 Push-Button Simulator" if not is_de else "🔘 Knopfdruck-Simulator")
        st.caption(
            "Inspired by Wunderland's ~270 real push buttons that bring scenes to life."
            if not is_de
            else "Inspiriert von den rund 270 echten Knopfdruck-Aktionen im Wunderland."
        )
        btn_label = sec["button_de"] if is_de else sec["button_en"]
        if st.button(f"🔴 {btn_label}", use_container_width=True):
            fallback_disp = sec["dispatch_de"] if is_de else sec["dispatch_en"]
            prompt_disp = (
                f"Write a funny, vivid 2-sentence miniature radio dispatch announcement for the push-button "
                f"action '{btn_label}' in Miniatur Wunderland's {section_name} section. "
                f"Language: {'German' if is_de else 'English'}."
            )
            st.session_state["dispatch_out"] = generate_ai_text(prompt_disp, fallback_disp)
            st.toast("Action triggered!" if not is_de else "Aktion ausgelöst!", icon="🚨")

        if "dispatch_out" in st.session_state:
            st.info(f"📻 **Live Radio / Durchsage:** {st.session_state['dispatch_out']}")

# ============================= TAB 2: CONTROL ROOM ==========================
with tab2:
    st.subheader(
        "Simulated Live Telemetry (Control Room 'The Brain')"
        if not is_de
        else "Simulierte Live-Telemetrie (Leitstelle)"
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Active Trains / Züge", "1,042", "+4 since 09:00")
    m2.metric("Knuffingen Flights", "498 / day", "On schedule")
    m3.metric("Carsystem Low Battery", "7 vehicles", "-2 charging", delta_color="inverse")
    m4.metric("Day/Night Cycle", "Dusk (19:45)", "Night in 4 min")

    # Simulated live incident table
    incident_df = pd.DataFrame([
        {"Unit": "ICE 508", "Section": "Hamburg", "Status": "Delayed +2m", "Detail": "Track switch #42 sensor recalibrating"},
        {"Unit": "Fire Engine #3", "Section": "Knuffingen", "Status": "Charging", "Detail": "Battery at 18% — docked at station"},
        {"Unit": "Lufthansa A380", "Section": "Knuffingen Airport", "Status": "Push-back", "Detail": "Cleared for runway takeoff cycle"},
        {"Unit": "Matterhorn Exp", "Section": "Switzerland", "Status": "Nominal", "Detail": "Climbing north helix at steady load"},
    ])
    st.dataframe(incident_df, use_container_width=True, hide_index=True)

    user_q = st.text_input(
        "Ask the Control-Room Copilot:" if not is_de else "Frage den Leitstellen-Copilot:",
        placeholder="e.g., Why is ICE 508 delayed? / Which cars need battery swaps tonight?",
    )
    if user_q:
        if is_operator:
            fb = (
                f"**[Operator Diagnostic]** Query: *{user_q}*\n\n"
                "• **ICE 508 (Hamburg):** Track switch #42 reported a brief reed-contact bounce. Auto-retry cleared; +2 min headway recovery active.\n"
                "• **Carsystem Maintenance:** 7 vehicles flagged below 20% NiMH threshold; routed to charging bays during tonight's shutdown."
            )
        else:
            fb = (
                f"**[Visitor-Friendly Explanation]**\n\n"
                "Right now, our miniature engineers noticed a tiny switch near Hamburg needed a quick check—just like a real railway! "
                "The red fire truck in Knuffingen is taking a quick nap on its charger so it stays fast for tomorrow's visitors."
            )
        prompt_ctrl = (
            f"You are an AI assistant in Miniatur Wunderland's control room. "
            f"Mode: {'Technical operator log' if is_operator else 'Warm, kid-friendly museum kiosk explanation'}. "
            f"Language: {'German' if is_de else 'English'}. "
            f"Live data: ICE 508 delayed 2m at Hamburg switch #42; Fire Engine #3 battery 18% charging; "
            f"Lufthansa A380 pushing back; 7 cars scheduled for battery swaps tonight. "
            f"Answer this question concisely: {user_q}"
        )
        st.markdown(f'<div class="card">{generate_ai_text(prompt_ctrl, fb)}</div>', unsafe_allow_html=True)

# ============================= TAB 3: CROWD & FLOW ==========================
with tab3:
    col_l, col_r = st.columns([1.2, 1])
    with col_l:
        st.subheader("Live Simulated Crowd Density" if not is_de else "Simulierte Auslastung")
        crowd_df = pd.DataFrame({
            "Section": list(SECTIONS.keys()),
            "Density (%)": [v["crowd"] for v in SECTIONS.values()],
        }).set_index("Section")
        st.bar_chart(crowd_df, color="#B8332A")

    with col_r:
        st.subheader("Build My Smart Route" if not is_de else "Meine smarte Route")
        mins = st.slider("Available time (minutes)" if not is_de else "Verfügbare Zeit (Minuten)", 45, 240, 120, 15)
        group = st.selectbox(
            "Group type" if not is_de else "Gruppe",
            ["Family with kids", "Rail & tech enthusiasts", "First-time visitors"]
            if not is_de
            else ["Familie mit Kindern", "Bahn- & Technikfans", "Erster Besuch"],
        )
        if st.button("🧭 Optimize My Route" if not is_de else "🧭 Route optimieren", type="primary"):
            sorted_secs = sorted(SECTIONS.items(), key=lambda x: x[1]["crowd"])
            start_time = datetime.now()
            step = max(15, mins // 4)
            route_lines = []
            for idx, (name, info) in enumerate(sorted_secs[:4]):
                t_slot = (start_time + timedelta(minutes=idx * step)).strftime("%H:%M")
                badge = "🟢 Low" if info["crowd"] < 55 else ("🟡 Medium" if info["crowd"] < 75 else "🔴 Busy")
                route_lines.append(f"**{idx+1}. {t_slot} — {name}** ({badge}, {info['crowd']}%)")
            st.success("Recommended low-crowd flow:" if not is_de else "Empfohlene Route:")
            for line in route_lines:
                st.markdown(line)
            st.caption(
                "Tip: Arrive at **Knuffingen Airport** right as the night cycle hits (~every 15 min) for the illuminated runway takeoff!"
                if not is_de
                else "Tipp: Plane **Knuffingen Airport** passend zum Nachtzyklus (~alle 15 Min.) für beleuchtete Starts ein!"
            )

# Footer
st.divider()
st.caption(
    "Concept note: Designed as an additive, non-intrusive AI layer respecting Wunderland's craftsmanship and "
    "existing control software/push-button ecosystem."
)
