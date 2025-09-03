#!/usr/bin/env python3

import requests
import json
import time
from datetime import datetime
from urllib.parse import urlparse

# APIs
SWAPI_BASE_URL = "https://swapi.info/api"  # New working SWAPI
ORACLE_URL = "https://makers-challenge.altscore.ai/v1/s1/e3/resources/oracle-rolodex"
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e3/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


def get_all_people():
    """Get all people from SWAPI with their homeworld info"""
    people = []
    url = f"{SWAPI_BASE_URL}/people"
    page = 1

    print("🚀 Recopilando datos del fragmento de holocrón...")

    while url:
        print(f"Consultando página {page} de personajes...")
        print(f"URL: {url}")

        try:
            response = requests.get(url)
            print(f"Response status: {response.status_code}")

            if response.status_code != 200:
                print(f"Error en SWAPI: {response.status_code}")
                print(f"Response content: {response.text[:500]}")
                break

            data = response.json()
            print(
                f"Response keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}"
            )

            # Check different possible response structures
            results = None
            if "results" in data:
                results = data["results"]
            elif isinstance(data, list):
                results = data
            elif "data" in data:
                results = data["data"]

            if results:
                print(f"Found {len(results)} people on this page")

                for person in results:
                    homeworld_url = person.get("homeworld")
                    homeworld_name = None

                    if homeworld_url:
                        # Get homeworld name
                        try:
                            print(f"  Fetching homeworld: {homeworld_url}")
                            hw_response = requests.get(homeworld_url)
                            if hw_response.status_code == 200:
                                hw_data = hw_response.json()
                                homeworld_name = hw_data.get("name")
                            time.sleep(0.2)
                        except Exception as e:
                            print(f"    Error fetching homeworld: {e}")
                            pass

                    people.append(
                        {
                            "name": person.get("name"),
                            "homeworld": homeworld_name,
                            "homeworld_url": homeworld_url,
                        }
                    )

                    print(f"  - {person.get('name')} de {homeworld_name}")

                # Get next page URL
                if isinstance(data, dict) and "next" in data and data["next"]:
                    url = data["next"]
                    page += 1
                else:
                    print("No next page found")
                    break

                time.sleep(0.5)  # Be nice to the API
            else:
                print("No results found in response")
                print(f"Full response: {data}")
                break

        except requests.RequestException as e:
            print(f"Error fetching people: {e}")
            break
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print(f"Response content: {response.text[:500]}")
            break

    print(f"✅ Total de personajes recopilados: {len(people)}")
    return people


def query_oracle_rolodex(character_name):
    """Query the Oracle Rolodex for character's Force affiliation"""
    try:
        params = {"name": character_name}
        response = requests.get(ORACLE_URL, headers=HEADERS, params=params)

        if response.status_code == 200:
            data = response.json()
            print(f"  Oracle respuesta para {character_name}: {data}")
            return data
        else:
            print(f"  Oracle error para {character_name}: {response.status_code}")
            return None

    except requests.RequestException as e:
        print(f"  Oracle request failed for {character_name}: {e}")
        return None


def decode_oracle_response(oracle_data, character_name):
    """Decode the Oracle's cryptic response about Force affiliation"""
    if not oracle_data:
        return None

    try:
        # Extract the base64 encoded string from oracle_notes
        if isinstance(oracle_data, dict) and "oracle_notes" in oracle_data:
            encoded_message = oracle_data["oracle_notes"]

            # Decode base64
            import base64

            decoded_bytes = base64.b64decode(encoded_message)
            decoded_message = decoded_bytes.decode("utf-8")

            print(f"    📜 Mensaje decodificado: {decoded_message}")

            # Analyze the decoded message
            message_lower = decoded_message.lower()

            # Look for Force affiliation keywords
            light_keywords = [
                "light side",
                "jedi",
                "light",
                "rebellion",
                "rebel",
                "good",
                "hero",
            ]
            dark_keywords = [
                "dark side",
                "sith",
                "dark",
                "empire",
                "imperial",
                "evil",
                "villain",
                "separatist",
            ]

            for keyword in light_keywords:
                if keyword in message_lower:
                    print(f"    → {character_name}: LADO LUMINOSO ({keyword})")
                    return "light"

            for keyword in dark_keywords:
                if keyword in message_lower:
                    print(f"    → {character_name}: LADO OSCURO ({keyword})")
                    return "dark"

            # If no clear indication, consider neutral/unknown
            print(f"    → {character_name}: NEUTRAL/DESCONOCIDO")
            return "neutral"

    except Exception as e:
        print(f"    ❌ Error decodificando para {character_name}: {e}")
        return None

    print(f"    → {character_name}: FORMATO DESCONOCIDO")
    return None


def calculate_force_balance_index(characters_by_planet):
    """Calculate Force Balance Index (IBF) for each planet"""
    planet_ibf = {}

    print("\n⚖️ Calculando Índice de Balance de la Fuerza para cada planeta...")

    for planet, characters in characters_by_planet.items():
        if not planet or planet == "unknown":
            continue

        light_count = 0
        dark_count = 0
        total_count = len(characters)

        print(f"\n🪐 {planet}:")

        for char in characters:
            char_name = char["name"]

            # Query Oracle for Force affiliation
            print(f"  Consultando Oracle sobre {char_name}...")
            oracle_response = query_oracle_rolodex(char_name)
            force_side = decode_oracle_response(oracle_response, char_name)

            if force_side == "light":
                light_count += 1
            elif force_side == "dark":
                dark_count += 1

            time.sleep(0.3)  # Be nice to the Oracle

        # Calculate IBF
        if total_count > 0:
            ibf = (light_count - dark_count) / total_count
            planet_ibf[planet] = {
                "ibf": ibf,
                "light_count": light_count,
                "dark_count": dark_count,
                "total_count": total_count,
                "characters": characters,
            }

            print(f"  📊 Estadísticas:")
            print(f"     Lado Luminoso: {light_count}")
            print(f"     Lado Oscuro: {dark_count}")
            print(f"     Total: {total_count}")
            print(f"     IBF: {ibf:.4f}")

    return planet_ibf


def find_most_balanced_planet(planet_ibf):
    """Find the planet with IBF closest to 0 (most balanced)"""
    most_balanced = None
    closest_to_zero = float("inf")

    print("\n🔍 Buscando el planeta con mayor equilibrio en la Fuerza...")

    for planet, data in planet_ibf.items():
        ibf = data["ibf"]
        distance_from_zero = abs(ibf)

        print(f"  {planet}: IBF = {ibf:.4f} (distancia de 0: {distance_from_zero:.4f})")

        if distance_from_zero < closest_to_zero:
            closest_to_zero = distance_from_zero
            most_balanced = planet

    return most_balanced, planet_ibf.get(most_balanced, {})


def submit_solution(planet_name):
    """Submit the planet with the most balanced Force"""
    try:
        payload = {"planet": planet_name}
        response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

        print(f"\n📡 Solución enviada: {planet_name}")
        print(f"Response status: {response.status_code}")
        print(f"Response: {response.text}")

        return response.status_code == 200
    except requests.RequestException as e:
        print(f"Failed to submit solution: {e}")
        return False


def main():
    print("⭐ La Búsqueda del Templo Sith Perdido ⭐")
    print("🌌 Año Galáctico 34 DBY")
    print("🚀 Iniciando misión de la Resistencia...")
    print(f"Tiempo de inicio: {datetime.now()}")
    print("=" * 60)

    # Step 1: Get all people and their homeworlds from SWAPI
    all_people = get_all_people()

    if not all_people:
        print("❌ No se pudieron obtener datos del holocrón")
        return

    # Step 2: Group characters by planet
    characters_by_planet = {}
    for person in all_people:
        homeworld = person["homeworld"]
        if homeworld:
            if homeworld not in characters_by_planet:
                characters_by_planet[homeworld] = []
            characters_by_planet[homeworld].append(person)

    print(f"\n🪐 Planetas encontrados: {len(characters_by_planet)}")
    for planet, chars in characters_by_planet.items():
        print(f"  - {planet}: {len(chars)} personajes")

    # Step 3: Calculate Force Balance Index for each planet
    planet_ibf = calculate_force_balance_index(characters_by_planet)

    if not planet_ibf:
        print("❌ No se pudo calcular el IBF para ningún planeta")
        return

    # Step 4: Find the most balanced planet
    balanced_planet, planet_data = find_most_balanced_planet(planet_ibf)

    if not balanced_planet:
        print("❌ No se encontró planeta balanceado")
        return

    print(f"\n🎯 Planeta con mayor equilibrio en la Fuerza:")
    print(f"   🪐 {balanced_planet}")
    print(f"   ⚖️ IBF: {planet_data.get('ibf', 0):.4f}")
    print(f"   ✨ Lado Luminoso: {planet_data.get('light_count', 0)}")
    print(f"   🌑 Lado Oscuro: {planet_data.get('dark_count', 0)}")
    print(f"   👥 Total: {planet_data.get('total_count', 0)}")

    # Save results
    result = {
        "timestamp": datetime.now().isoformat(),
        "most_balanced_planet": balanced_planet,
        "planet_data": planet_data,
        "all_planets_ibf": planet_ibf,
    }

    with open("e3.json", "w") as f:
        json.dump(result, f, indent=2)

    print("📁 Datos guardados en e3.json")

    # Step 5: Submit solution
    if submit_solution(balanced_planet):
        print("🎉 ¡El templo Sith ha sido localizado!")
        print("✨ La Resistencia ha triunfado! ⭐")
    else:
        print("❌ Error al transmitir coordenadas del templo")


if __name__ == "__main__":
    main()
