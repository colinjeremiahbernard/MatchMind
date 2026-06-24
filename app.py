# pylint: disable=broad-exception-caught
"""
MatchMind 2026 - World Cup Fan Intelligence Hub
Backend powered by IBM Granite via watsonx.ai
"""

import os
import json
import logging
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ── IBM watsonx.ai ────────────────────────────────────────────────────────────
try:
    from ibm_watsonx_ai import Credentials
    from ibm_watsonx_ai.foundation_models import ModelInference
    from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams
    IBM_AVAILABLE = True
except ImportError:
    IBM_AVAILABLE = False
    logging.warning("ibm-watsonx-ai not installed. Running in DEMO mode.")

# ── App Setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static", static_url_path="")
app.config["JSON_ENSURE_ASCII"] = False
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
PROMPTS_DIR = BASE_DIR / "prompts"

# ── Load Data ─────────────────────────────────────────────────────────────────
with open(DATA_DIR / "teams.json", encoding="utf-8") as f:
    TEAMS_DATA = json.load(f)["teams"]

with open(DATA_DIR / "groups.json", encoding="utf-8") as f:
    GROUPS_DATA = json.load(f)["groups"]

with open(DATA_DIR / "fixtures.json", encoding="utf-8") as f:
    FIXTURES_DATA = json.load(f)["fixtures"]

with open(PROMPTS_DIR / "chat_system.txt", encoding="utf-8") as f:
    CHAT_SYSTEM_PROMPT = f.read()

with open(PROMPTS_DIR / "prediction_system.txt", encoding="utf-8") as f:
    PREDICTION_SYSTEM_PROMPT = f.read()

# Build team lookup
TEAMS_LOOKUP = {t["name"].lower(): t for t in TEAMS_DATA}


# ── IBM Granite Client ─────────────────────────────────────────────────────────
def get_granite_model():
    """Initialize and return IBM Granite model via watsonx.ai."""
    if not IBM_AVAILABLE:
        return None

    api_key = os.getenv("WATSONX_API_KEY", "")
    project_id = os.getenv("WATSONX_PROJECT_ID", "")
    url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")

    if not api_key or api_key == "your_ibm_cloud_api_key_here":
        logger.warning("No valid WATSONX_API_KEY found. Running in DEMO mode.")
        return None

    try:
        credentials = Credentials(url=url, api_key=api_key) # type: ignore
        model = ModelInference( # type: ignore
            model_id="ibm/granite-3-3-8b-instruct",
            credentials=credentials,
            project_id=project_id,
            params={
                GenParams.MAX_NEW_TOKENS: 1024, # type: ignore
                GenParams.TEMPERATURE: 0.7, # type: ignore
                GenParams.TOP_P: 0.9, # type: ignore
            }
        )
        return model
    except Exception as e:
        logger.error(f"Failed to initialize Granite model: {e}")
        return None


def build_team_context(team_names=None):
    """Build a compact context string about specified teams (or all teams)."""
    if team_names:
        teams = [t for t in TEAMS_DATA if t["name"].lower() in [n.lower() for n in team_names]]
    else:
        teams = TEAMS_DATA[:16]  # Top 16 for general context

    lines = []
    for t in teams:
        form_str = "-".join(t["recent_form"])
        lines.append(
            f"{t['flag']} {t['name']} (Group {t['group']}, FIFA #{t['fifa_rank']}): "
            f"Key players: {', '.join(t['key_players'][:3])}. "
            f"Style: {t['style']}. Form: {form_str}. "
            f"Strengths: {t['strengths']}. Weaknesses: {t['weaknesses']}."
        )
    return "\n".join(lines)


def query_granite(system_prompt, user_message, model=None):
    """Query IBM Granite with a system + user message."""
    if model is None:
        model = get_granite_model()

    if model is None:
        return None  # Will use demo fallback

    full_prompt = f"<|system|>\n{system_prompt}\n<|user|>\n{user_message}\n<|assistant|>\n"

    try:
        response = model.generate_text(prompt=full_prompt)
        return response
    except Exception as e:
        logger.error(f"Granite query failed: {e}")
        return None


# ── Demo Fallbacks ─────────────────────────────────────────────────────────────
DEMO_CHAT_RESPONSES = [
    "Great question! World Cup 2026 is shaping up to be the most exciting tournament ever with 48 teams across three host nations. Argentina enter as defending champions, but France and Brazil are breathing down their necks. The expanded format means more upsets, more drama, and more unforgettable moments. Who are you rooting for?",
    "The 2026 World Cup is the first ever to feature 48 teams, playing across venues in the USA, Canada, and Mexico. With 104 matches total — up from 64 in 2022 — fans get more football than ever. The new format has 12 groups of 4, with the top 2 from each group plus the 8 best third-placed teams advancing to the Round of 32.",
    "Brilliant analysis territory! The group stage is where the drama begins. Keep your eye on Group D — Brazil vs Uruguay is a South American derby that could be absolutely electric. Group K is the one everyone in the USA is watching, with the home team facing Ecuador and Austria. The pressure on Pochettino's side is immense.",
]

DEMO_PREDICTION = {
    "match": "Demo Match (IBM Granite not configured)",
    "headline": "Connect IBM Granite to unlock real AI predictions",
    "prediction": {
        "winner": "Team A",
        "confidence": "Medium",
        "likely_scoreline": "2-1",
        "probability": {"home_win": 45, "draw": 25, "away_win": 30}
    },
    "key_factors": [
        "FIFA ranking advantage: The higher-ranked team has a proven quality edge at tournament level",
        "Recent form: Current momentum matters — form beats reputation in knockout-style group matches",
        "Key player fitness: World Cup squads live and die by the availability of their star player"
    ],
    "player_to_watch": {
        "team": "Team A",
        "player": "Star Player",
        "reason": "Set up your IBM watsonx.ai credentials to get real AI-powered player analysis from IBM Granite."
    },
    "tactical_preview": "This is a demo prediction. To see real IBM Granite-powered match analysis, add your WATSONX_API_KEY and WATSONX_PROJECT_ID to a .env file in the project root. The AI will then analyze playing styles, head-to-head records, squad depth, and tactical matchups.",
    "x_factor": "IBM Granite AI — add your credentials to unlock real match intelligence powered by IBM's foundation model.",
    "verdict": "Configure your IBM watsonx.ai credentials to experience the full power of MatchMind 2026's AI prediction engine."
}

_demo_chat_idx = 0


# ── API Routes ─────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/status")
def status():
    """Check if IBM Granite is configured."""
    api_key = os.getenv("WATSONX_API_KEY", "")
    configured = IBM_AVAILABLE and bool(api_key) and api_key != "your_ibm_cloud_api_key_here"
    return jsonify({
        "status": "ok",
        "ibm_granite_configured": configured,
        "ibm_sdk_available": IBM_AVAILABLE,
        "model": "ibm/granite-3-3-8b-instruct",
        "teams_loaded": len(TEAMS_DATA),
        "fixtures_loaded": len(FIXTURES_DATA)
    })


@app.route("/api/teams")
def get_teams():
    """Return all teams (sorted by FIFA rank)."""
    sorted_teams = sorted(TEAMS_DATA, key=lambda t: t["fifa_rank"])
    return jsonify({"teams": sorted_teams, "count": len(sorted_teams)})


@app.route("/api/groups")
def get_groups():
    """Return group stage data with team details."""
    enriched_groups = []
    for group in GROUPS_DATA:
        team_details = []
        for team_name in group["teams"]:
            team = next((t for t in TEAMS_DATA if t["name"].lower() == team_name.lower()), None)
            if team:
                team_details.append({
                    "name": team["name"],
                    "flag": team["flag"],
                    "fifa_rank": team["fifa_rank"],
                    "confederation": team["confederation"]
                })
        group_fixtures = [f for f in FIXTURES_DATA if f["group"] == group["id"]]
        enriched_groups.append({
            **group,
            "team_details": team_details,
            "fixtures": group_fixtures
        })
    return jsonify({"groups": enriched_groups})


@app.route("/api/chat", methods=["POST"])
def chat():
    """Chat endpoint — powered by IBM Granite."""
    global _demo_chat_idx
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "message required"}), 400

    user_message = data["message"].strip()
    if not user_message:
        return jsonify({"error": "message cannot be empty"}), 400

    # Build context — find mentioned teams
    mentioned_teams = [
        t["name"] for t in TEAMS_DATA
        if t["name"].lower() in user_message.lower()
    ]

    team_context = build_team_context(mentioned_teams if mentioned_teams else None)
    groups_summary = "\n".join([
        f"Group {g['id']}: {', '.join(g['teams'])}" for g in GROUPS_DATA
    ])

    full_user_message = f"""World Cup 2026 Team Context:
{team_context}

Group Stage Overview:
{groups_summary}

Fan Question: {user_message}"""

    model = get_granite_model()
    response_text = query_granite(CHAT_SYSTEM_PROMPT, full_user_message, model)

    if response_text is None:
        # Demo mode fallback
        response_text = DEMO_CHAT_RESPONSES[_demo_chat_idx % len(DEMO_CHAT_RESPONSES)]
        _demo_chat_idx += 1
        is_demo = True
    else:
        is_demo = False

    return jsonify({
        "response": response_text,
        "is_demo": is_demo,
        "mentioned_teams": mentioned_teams
    })


@app.route("/api/predict", methods=["POST"])
def predict():
    """Match prediction endpoint — powered by IBM Granite."""
    data = request.get_json()
    if not data or "team_a" not in data or "team_b" not in data:
        return jsonify({"error": "team_a and team_b required"}), 400

    team_a_name = data["team_a"].strip()
    team_b_name = data["team_b"].strip()

    # Find teams
    team_a = next((t for t in TEAMS_DATA if t["name"].lower() == team_a_name.lower()), None)
    team_b = next((t for t in TEAMS_DATA if t["name"].lower() == team_b_name.lower()), None)

    if not team_a:
        return jsonify({"error": f"Team not found: {team_a_name}"}), 404
    if not team_b:
        return jsonify({"error": f"Team not found: {team_b_name}"}), 404

    # Check if they're in the same group
    same_group_fixture = next(
        (f for f in FIXTURES_DATA
         if (f["home"].lower() == team_a_name.lower() and f["away"].lower() == team_b_name.lower()) or
            (f["home"].lower() == team_b_name.lower() and f["away"].lower() == team_a_name.lower())),
        None
    )

    fixture_context = ""
    if same_group_fixture:
        fixture_context = f"\nActual fixture: {same_group_fixture['home']} vs {same_group_fixture['away']} on {same_group_fixture['date']} at {same_group_fixture['venue']}."

    def fmt_team(t):
        return (
            f"{t['flag']} {t['name']} — FIFA Rank: #{t['fifa_rank']}, Group: {t['group']}\n"
            f"  Coach: {t['coach']}\n"
            f"  Style: {t['style']}\n"
            f"  Key Players: {', '.join(t['key_players'])}\n"
            f"  Recent Form: {' '.join(t['recent_form'])}\n"
            f"  Strengths: {t['strengths']}\n"
            f"  Weaknesses: {t['weaknesses']}\n"
            f"  World Cup Titles: {t['world_cup_titles']}"
        )

    user_message = f"""Analyze this World Cup 2026 match:

TEAM A (Home): {fmt_team(team_a)}

TEAM B (Away): {fmt_team(team_b)}
{fixture_context}

Generate a detailed match prediction in the specified JSON format."""

    model = get_granite_model()
    response_text = query_granite(PREDICTION_SYSTEM_PROMPT, user_message, model)

    if response_text is None:
        # Demo mode
        demo = dict(DEMO_PREDICTION)
        demo["match"] = f"{team_a['name']} vs {team_b['name']}"
        demo["prediction"]["winner"] = team_a["name"] if team_a["fifa_rank"] < team_b["fifa_rank"] else team_b["name"]
        return jsonify({"prediction": demo, "is_demo": True, "fixture": same_group_fixture})

    # Parse JSON from Granite response
    try:
        # Try to extract JSON from response
        assert response_text is not None
        response_text = str(response_text)
        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            prediction = json.loads(json_str)
        else:
            raise ValueError("No JSON found in response")
    except (json.JSONDecodeError, ValueError) as e:
        logger.error(f"Failed to parse Granite prediction JSON: {e}\nResponse: {response_text}")
        # Return raw text as a fallback
        prediction = {
            "match": f"{team_a['name']} vs {team_b['name']}",
            "headline": "AI Analysis Generated",
            "raw_analysis": response_text,
            "prediction": {"winner": "See analysis", "confidence": "See analysis",
                           "likely_scoreline": "TBD",
                           "probability": {"home_win": 40, "draw": 25, "away_win": 35}},
            "key_factors": ["See full analysis above"],
            "player_to_watch": {"team": "", "player": "", "reason": "See full analysis"},
            "tactical_preview": response_text,
            "x_factor": "",
            "verdict": ""
        }

    return jsonify({"prediction": prediction, "is_demo": False, "fixture": same_group_fixture})


@app.route("/api/team/<team_name>")
def get_team(team_name):
    """Get details for a specific team."""
    team = next((t for t in TEAMS_DATA if t["name"].lower() == team_name.lower()), None)
    if not team:
        return jsonify({"error": f"Team not found: {team_name}"}), 404

    team_fixtures = [
        f for f in FIXTURES_DATA
        if f["home"].lower() == team_name.lower() or f["away"].lower() == team_name.lower()
    ]

    return jsonify({"team": team, "fixtures": team_fixtures})


if __name__ == "__main__":
    import sys
    # Ensure UTF-8 output on Windows
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8', errors='replace') # type: ignore

    print("\n" + "="*60)
    print("  MatchMind 2026 -- World Cup Fan Intelligence Hub")
    print("  Powered by IBM Granite via watsonx.ai")
    print("="*60)
    api_key = os.getenv("WATSONX_API_KEY", "")
    if api_key and api_key != "your_ibm_cloud_api_key_here":
        print("[OK] IBM Granite: CONFIGURED")
    else:
        print("[!]  IBM Granite: NOT CONFIGURED (running in demo mode)")
        print("     -> Copy .env.example to .env and add your IBM credentials")
    print(f"[OK] Teams loaded: {len(TEAMS_DATA)}")
    print(f"[OK] Fixtures loaded: {len(FIXTURES_DATA)}")
    print("\n[*]  Open: http://localhost:5000\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
