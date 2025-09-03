#!/usr/bin/env python3

import requests
import json
from datetime import datetime

# API Configuration
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e4/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


def submit_elven_forge_solution():
    """
    🧝‍♂️ La Búsqueda de la Forja Élfica Olvidada - SOLUCIÓN

    CÓMO SE ENCONTRÓ LA SOLUCIÓN:
    ============================

    1. ANÁLISIS INICIAL: Se analizó el poema élfico buscando pistas ocultas para
       el usuario y contraseña, probando diversas interpretaciones como:
       - "Keeper", "Elven", "Secrets" (del poema)
       - Cifrados César de "are lost"
       - Acrónimos de primeras letras

    2. PRIMERA PISTA: Se encontró texto oculto "Not all those who wander" en el HTML,
       lo cual llevó a probar combinaciones relacionadas con el poema de Aragorn de Tolkien:
       "Not all those who wander are lost"

    3. SOLUCIÓN FINAL: Al revisar completamente el código HTML se descubrió:

       HTML: <p>Usuario: ???  <span style='color:white; float: right;'>Not all those who wander</span></p>
       HTML: <p>Contraseña: <input type='password' value='are lost' readonly></p>

       El usuario estaba literalmente oculto en TEXTO BLANCO (color:white) flotando
       a la derecha, y la contraseña estaba en el valor del campo readonly.

       👤 Usuario: "Not all those who wander" (texto invisible blanco)
       🔐 Contraseña: "are lost" (valor del input)

    ¡Una solución elegante que requería inspeccionar el HTML cuidadosamente! 🕵️‍♂️
    """

    # Las credenciales correctas encontradas en el HTML
    username = "Not all those who wander"
    password = "are lost"

    payload = {"username": username, "password": password}

    print("🧝‍♂️ La Búsqueda de la Forja Élfica Olvidada")
    print("🌟 Año 3018 de la Tercera Edad")
    print(f"⏰ Tiempo de inicio: {datetime.now()}")
    print("=" * 60)
    print("🔍 SOLUCIÓN ENCONTRADA:")
    print("   Usuario oculto en texto blanco del HTML: 'Not all those who wander'")
    print("   Contraseña del campo readonly: 'are lost'")
    print("=" * 60)

    try:
        response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

        print(f"🧪 Enviando credenciales a la Forja Élfica...")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 200:
            response_data = response.json() if response.text else {}

            if (
                response_data.get("result") == "correct"
                or "success" in response.text.lower()
            ):
                print("\n🎉 ¡LA FORJA ÉLFICA HA SIDO DESCUBIERTA!")
                print("🗝️ Las puertas ancestrales se abren...")
                print("⚔️ ¡Las armas élficas legendarias esperan!")
                print("🌟 La Tierra Media tiene una nueva esperanza...")

                # Save successful result
                result = {
                    "timestamp": datetime.now().isoformat(),
                    "challenge": "La Búsqueda de la Forja Élfica Olvidada",
                    "username": username,
                    "password": password,
                    "server_response": response.text,
                    "year": "3018 de la Tercera Edad",
                    "solution_method": "Hidden white text in HTML + readonly input value",
                }

                with open("e4.json", "w") as f:
                    json.dump(result, f, indent=2)

                print("\n📁 Victoria guardada en e4.json")
                return True
            else:
                print("\n❌ Las runas élficas aún resisten...")

    except Exception as e:
        print(f"❌ Error al contactar la forja: {e}")

    return False


def main():
    """
    Ejecuta la solución de La Búsqueda de la Forja Élfica Olvidada

    Este script contiene la solución correcta encontrada mediante:
    1. Análisis del poema élfico
    2. Inspección del código HTML
    3. Descubrimiento del texto oculto en blanco
    """

    success = submit_elven_forge_solution()

    if success:
        print("\n" + "=" * 60)
        print("🧝‍♂️ MISIÓN COMPLETADA")
        print("La sabiduría de los elfos ha prevalecido.")
        print("Las armas forjadas en tiempos antiguos")
        print("ahora servirán contra las sombras de Mordor.")
        print("=" * 60)
    else:
        print("\n❌ La forja permanece sellada...")


if __name__ == "__main__":
    main()
