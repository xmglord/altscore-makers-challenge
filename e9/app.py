#!/usr/bin/env python3

from flask import Flask, jsonify, request
import os

app = Flask(__name__)

# Phase change curve parameters from the engineer's notebook
# y = P (pressure), x = v (specific volume)
# P = m * v + b, so v = (P - b) / m

# Liquid curve: m = 199000/49, b = -59/14
LIQUID_SLOPE = 199000 / 49
LIQUID_INTERCEPT = -59 / 14

# Vapor curve: m = -19900/59993, b = 11999993/1199860
VAPOR_SLOPE = -19900 / 59993
VAPOR_INTERCEPT = 11999993 / 1199860


@app.route("/phase-change-diagram", methods=["GET"])
def get_phase_change_diagram():
    """
    Calculate specific volumes for liquid and vapor phases at given pressure
    Using P = m * v + b, solve for v = (P - b) / m
    """
    try:
        # Get pressure parameter from query string
        pressure = request.args.get("pressure", type=float)

        if pressure is None:
            return jsonify({"error": "Missing required parameter 'pressure'"}), 400

        if pressure < 0:
            return jsonify({"error": "Pressure must be non-negative"}), 400

        # Calculate specific volumes using v = (P - b) / m
        specific_volume_liquid = (pressure - LIQUID_INTERCEPT) / LIQUID_SLOPE
        specific_volume_vapor = (pressure - VAPOR_INTERCEPT) / VAPOR_SLOPE

        return jsonify(
            {
                "specific_volume_liquid": specific_volume_liquid,
                "specific_volume_vapor": specific_volume_vapor,
            }
        )

    except ValueError:
        return jsonify({"error": "Invalid pressure value. Must be a number."}), 400
    except ZeroDivisionError:
        return (
            jsonify(
                {"error": "Mathematical error: Division by zero in curve calculation"}
            ),
            500,
        )
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify(
        {
            "status": "healthy",
            "message": "🚀 Nave a la Deriva - Phase Change API",
            "year": 2315,
        }
    )


@app.route("/", methods=["GET"])
def home():
    """Home endpoint with API information"""
    return jsonify(
        {
            "message": "🚀 Nave a la Deriva - Phase Change Repair System",
            "year": 2315,
            "mission": "Reconstruct corrupted hydraulic fluid phase change data",
            "endpoints": {
                "phase_diagram": "/phase-change-diagram?pressure=<value>",
                "health": "/health",
            },
            "example": {
                "request": "/phase-change-diagram?pressure=10",
                "description": "Get specific volumes at 10 MPa pressure",
            },
            "engineer_note": "Wubba Lubba Dub-Dub! - Found in corrupted logbook",
            "formula": "v = (P - b) / m where P=pressure, v=specific_volume",
        }
    )


if __name__ == "__main__":
    # Use PORT environment variable or default to 5000
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
