from flask import Flask, request, jsonify
from datetime import date
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)  # Allow frontend to access API

# ===== CONFIG =====
DAILY_LIMITS = {"free": 10, "pro": 100}
POLLINATIONS_API_BASE = "https://image.pollinations.ai/prompt/"
# ==================

# In-memory storage (for demo; replace with DB for real app)
users = {}  # {user_id: {"count": int, "date": str, "plan": str}}

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.json
        prompt = data.get("prompt")
        user_id = data.get("user_id")  # Google email or unique account ID
        plan = data.get("plan", "free").lower()  # "free" or "pro"

        # --- Validate request ---
        if not prompt or not user_id:
            return jsonify({"error": "Missing prompt or user_id"}), 400
        if plan not in DAILY_LIMITS:
            return jsonify({"error": "Invalid plan"}), 400

        today = date.today().isoformat()

        # --- Initialize or reset user daily count ---
        if user_id not in users or users[user_id]["date"] != today:
            users[user_id] = {"count": 0, "date": today, "plan": plan}

        # --- Check daily limit ---
        if users[user_id]["count"] >= DAILY_LIMITS[plan]:
            return jsonify({
                "error": f"Daily limit reached for {plan} plan",
                "remaining": 0
            }), 403

        users[user_id]["count"] += 1
        remaining = DAILY_LIMITS[plan] - users[user_id]["count"]

        # --- Call Pollinations API ---
        # For demo, you can tweak prompt for free/pro plan (optional)
        final_prompt = f"{prompt}"
        if plan == "pro":
            final_prompt += ", high quality, ultra detailed"

        image_url = f"{POLLINATIONS_API_BASE}{final_prompt}"

        # Optional: test API call to ensure URL is reachable
        # r = requests.get(image_url)
        # if r.status_code != 200:
        #     return jsonify({"error": "Pollinations API failed"}), 500

        return jsonify({
            "image": image_url,
            "remaining": remaining,
            "plan": plan
        })

    except Exception as e:
        return jsonify({"error": f"Unexpected server error: {str(e)}"}), 500

# --- Health check ---
@app.route("/", methods=["GET"])
def index():
    return jsonify({"status": "Backend running ✅"})

# --- Run server ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
