#!/usr/bin/env python3

import requests
import json
import time
from datetime import datetime

API_URL = "https://makers-challenge.altscore.ai/v1/s1/e2/resources/stars"
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e2/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


def get_stars_page(page=1, sort_by="id", sort_direction="asc"):
    """Get stars data from a specific page with sorting"""
    try:
        params = {"page": page, "sort-by": sort_by, "sort-direction": sort_direction}

        response = requests.get(API_URL, headers=HEADERS, params=params)

        print(f"Request URL: {response.url}")
        print(f"Response status: {response.status_code}")

        # Check for hidden information in headers
        print("\n--- Response Headers ---")
        for key, value in response.headers.items():
            print(f"{key}: {value}")
        print("------------------------\n")

        if response.status_code == 200:
            data = response.json()
            print(f"Page {page} data: {data}")
            return data, response.headers
        else:
            print(f"HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            return None, None

    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return None, None


def explore_nebula():
    """Explore the Lyra nebula to collect all star data"""
    all_stars = []

    print("🌌 Explorando la nebulosa estelar Lyra...")
    print("=" * 60)

    # Based on the hint about "cosmic order", let's try resonance ascending first
    sort_by = "resonance"
    sort_direction = "asc"

    print(f"\n--- Usando ordenamiento cósmico: {sort_by} {sort_direction} ---")

    page = 1
    while True:
        print(f"\nSalto estelar #{page} (sort: {sort_by} {sort_direction})")

        data, headers = get_stars_page(page, sort_by, sort_direction)

        if not data:
            print("No se recibió respuesta de la API")
            break

        # The data is an array directly, not wrapped in a "stars" key
        if isinstance(data, list) and data:
            stars = data
            print(f"Estrellas encontradas en esta página: {len(stars)}")

            for star in stars:
                position = star.get("position", {})
                print(
                    f"  - ID: {star.get('id')[:8]}..., Resonancia: {star.get('resonance')}, Posición: ({position.get('x'):.3f}, {position.get('y'):.3f}, {position.get('z'):.3f})"
                )

            all_stars.extend(stars)
            page += 1

            # Safety limit based on total count (100 stars / 3 per page = ~34 pages)
            if page > 35:
                print("Límite de seguridad alcanzado")
                break
        else:
            print("No hay más estrellas en esta página o formato inesperado")
            break

        time.sleep(0.2)  # Be nice to the API

    return all_stars


def calculate_average_resonance(stars):
    """Calculate the average resonance of all stars"""
    if not stars:
        return None

    resonances = []

    print(f"\nCalculando resonancia promedio de {len(stars)} estrellas...")

    for star in stars:
        resonance = star.get("resonance")
        if resonance is not None:
            resonances.append(float(resonance))
            print(f"  - Estrella ID {star.get('id')}: resonancia {resonance}")

    if not resonances:
        return None

    average = sum(resonances) / len(resonances)
    print(f"\nResonancia promedio calculada: {average}")

    return average


def submit_solution(average_resonance):
    """Submit the calculated average resonance as solution"""
    try:
        # Round to nearest integer as API expects integer
        rounded_average = round(average_resonance)
        payload = {"average_resonance": rounded_average}
        response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

        print(
            f"\nSolution submitted: {rounded_average} (original: {average_resonance})"
        )
        print(f"Response status: {response.status_code}")
        print(f"Response: {response.text}")

        return response.status_code == 200
    except requests.RequestException as e:
        print(f"Failed to submit solution: {e}")
        return False


def main():
    print("🌌 ¡El Enigma Cósmico de Kepler-452b!")
    print("🚀 CSS Hawking iniciando misión...")
    print(f"Tiempo de inicio: {datetime.now()}")
    print("=" * 60)

    # Explore the nebula and collect all star data
    all_stars = explore_nebula()

    if not all_stars:
        print("❌ No se pudieron obtener datos de estrellas")
        return

    print(f"\n✅ Total de estrellas recolectadas: {len(all_stars)}")

    # Remove duplicates based on star ID (in case we got the same stars in different orders)
    unique_stars = {}
    for star in all_stars:
        star_id = star.get("id")
        if star_id not in unique_stars:
            unique_stars[star_id] = star

    unique_stars_list = list(unique_stars.values())
    print(f"✅ Estrellas únicas: {len(unique_stars_list)}")

    # Calculate average resonance
    average_resonance = calculate_average_resonance(unique_stars_list)

    if average_resonance is None:
        print("❌ No se pudo calcular la resonancia promedio")
        return

    # Save results
    result = {
        "timestamp": datetime.now().isoformat(),
        "total_stars": len(unique_stars_list),
        "stars": unique_stars_list,
        "average_resonance": average_resonance,
    }

    with open("e2.json", "w") as f:
        json.dump(result, f, indent=2)

    print("📁 Datos guardados en e2.json")

    # Submit solution
    if submit_solution(average_resonance):
        print("🎉 ¡Solución enviada exitosamente al Oráculo!")
        print("¡El Oráculo ha aceptado tu respuesta! 🌟")
    else:
        print("❌ Error al enviar solución al Oráculo")


if __name__ == "__main__":
    main()
