#!/usr/bin/env python3

import requests
import json
import time
import math
from datetime import datetime

API_URL = "https://makers-challenge.altscore.ai/v1/s1/e1/resources/measurement"
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e1/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


def get_measurement():
    """Get measurement data from the scanner"""
    try:
        response = requests.get(API_URL, headers=HEADERS)
        if response.status_code == 200:
            data = response.json()
            return data
        else:
            print(f"HTTP Error: {response.status_code}")
            return None
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return None


def is_valid_measurement(data):
    """Check if the measurement data is valid (not failed)"""
    if not data:
        return False

    distance = data.get("distance", "")
    time_val = data.get("time", "")

    # Check if we got actual numeric values instead of error messages
    return not (isinstance(distance, str) and "failed" in distance.lower()) and not (
        isinstance(time_val, str) and "failed" in time_val.lower()
    )


def calculate_velocity(distance, time):
    """Calculate orbital velocity and round to nearest integer"""
    try:
        # Extract numeric values from strings like "585 AU" and "1.4444444444444444 hours"
        import re

        # Extract number from distance string
        if isinstance(distance, str):
            dist_match = re.search(r"([0-9]+\.?[0-9]*)", distance)
            if dist_match:
                dist_float = float(dist_match.group(1))
            else:
                return None
        else:
            dist_float = float(distance)

        # Extract number from time string
        if isinstance(time, str):
            time_match = re.search(r"([0-9]+\.?[0-9]*)", time)
            if time_match:
                time_float = float(time_match.group(1))
            else:
                return None
        else:
            time_float = float(time)

        if time_float == 0:
            return None

        velocity = dist_float / time_float
        return round(velocity)
    except (ValueError, TypeError):
        return None


def submit_solution(velocity):
    """Submit the calculated velocity as solution"""
    try:
        payload = {"speed": velocity}
        response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

        print(f"Solution submitted: {velocity}")
        print(f"Response status: {response.status_code}")
        print(f"Response: {response.text}")

        return response.status_code == 200
    except requests.RequestException as e:
        print(f"Failed to submit solution: {e}")
        return False


def main():
    print("🛰️ La Sonda Silenciosa - Scanner iniciado...")
    print(f"Tiempo de inicio: {datetime.now()}")
    print("Buscando lectura válida del escáner...")
    print("-" * 50)

    attempt = 1

    while True:
        print(f"Intento #{attempt} - {datetime.now().strftime('%H:%M:%S')}")

        # Get measurement
        data = get_measurement()

        if data:
            print(f"Respuesta recibida: {data}")

            # Check if measurement is valid
            if is_valid_measurement(data):
                print("✅ ¡Lectura exitosa obtenida!")

                distance = data["distance"]
                time_val = data["time"]

                print(f"Distancia: {distance} UA")
                print(f"Tiempo: {time_val} horas")

                # Calculate velocity
                velocity = calculate_velocity(distance, time_val)

                if velocity is not None:
                    print(f"Velocidad orbital calculada: {velocity} UA/hora")

                    # Save the data to file
                    result = {
                        "timestamp": datetime.now().isoformat(),
                        "distance": distance,
                        "time": time_val,
                        "velocity": velocity,
                        "attempt": attempt,
                    }

                    with open("e1.json", "w") as f:
                        json.dump(result, f, indent=2)

                    print("Datos guardados en e1.json")

                    # Submit solution
                    if submit_solution(velocity):
                        print("🎉 ¡Solución enviada exitosamente!")
                        break
                    else:
                        print("❌ Error al enviar solución")
                else:
                    print("❌ Error al calcular velocidad")
            else:
                print("❌ Lectura fallida, reintentando...")
        else:
            print("❌ No se pudo obtener respuesta")

        attempt += 1

        # Wait before next attempt
        time.sleep(1)

        # Safety break after too many attempts
        if attempt > 1000:
            print("⚠️ Demasiados intentos, deteniendo...")
            break


if __name__ == "__main__":
    main()
