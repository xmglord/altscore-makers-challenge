#!/usr/bin/env python3

from flask import Flask, jsonify, render_template_string
import random

app = Flask(__name__)

# System codes mapping
SYSTEM_CODES = {
    "navigation": "NAV-01",
    "communications": "COM-02",
    "life_support": "LIFE-03",
    "engines": "ENG-04",
    "deflector_shield": "SHLD-05",
}

# Available damaged systems
SYSTEMS = list(SYSTEM_CODES.keys())

# Global variable to store the selected damaged system
selected_system = None


@app.route("/status", methods=["GET"])
def get_status():
    """
    First endpoint: Returns the damaged system status
    Picks one system randomly on first call and maintains it for consistency
    """
    global selected_system

    if selected_system is None:
        selected_system = random.choice(SYSTEMS)

    return jsonify({"damaged_system": selected_system})


@app.route("/repair-bay", methods=["GET"])
def get_repair_bay():
    """
    Second endpoint: Returns HTML page with repair code
    Uses the same damaged system from /status endpoint
    """
    global selected_system

    # If /status hasn't been called yet, select a system
    if selected_system is None:
        selected_system = random.choice(SYSTEMS)

    # Get the corresponding code for the damaged system
    repair_code = SYSTEM_CODES[selected_system]

    # HTML template with anchor-point div
    html_template = """<!DOCTYPE html>
<html>
<head>
    <title>Repair</title>
</head>
<body>
<div class="anchor-point">{{ repair_code }}</div>
</body>
</html>"""

    return render_template_string(html_template, repair_code=repair_code)


@app.route("/teapot", methods=["POST"])
def post_teapot():
    """
    Third endpoint: Returns HTTP 418 (I'm a teapot) status code
    """
    return jsonify({"message": "I'm a teapot", "status": 418}), 418


@app.route("/", methods=["GET"])
def home():
    """
    Optional: Home endpoint for testing
    """
    return jsonify(
        {
            "message": "🚀 Nave a la Deriva - Robot Repair API",
            "endpoints": {
                "status": "/status (GET)",
                "repair_bay": "/repair-bay (GET)",
                "teapot": "/teapot (POST)",
            },
            "year": 2315,
            "mission": "Simulate distress call for repair robot",
        }
    )


@app.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint for monitoring
    """
    return jsonify({"status": "healthy", "timestamp": "2315-01-01T00:00:00Z"})


if __name__ == "__main__":
    # Run in debug mode for local testing
    app.run(debug=True, host="0.0.0.0", port=5000)
