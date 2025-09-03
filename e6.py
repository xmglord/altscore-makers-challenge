#!/usr/bin/env python3

import requests
import json
import time
from datetime import datetime
from collections import defaultdict

# API Configuration
POKEAPI_BASE_URL = "https://pokeapi.co/api/v2"
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e6/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}

# Expected types in alphabetical order
EXPECTED_TYPES = [
    "bug",
    "dark",
    "dragon",
    "electric",
    "fairy",
    "fighting",
    "fire",
    "flying",
    "ghost",
    "grass",
    "ground",
    "ice",
    "normal",
    "poison",
    "psychic",
    "rock",
    "steel",
    "water",
]


class CiudadPrismaInfiltration:
    def __init__(self):
        self.pokemon_cache = {}  # Cache to avoid duplicate Pokemon requests
        self.type_data = {}

    def get_all_types(self):
        """Get all Pokemon types from PokeAPI"""
        print("🔍 Obteniendo todos los tipos de Pokémon...")

        url = f"{POKEAPI_BASE_URL}/type"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                types_list = []

                for type_info in data["results"]:
                    type_name = type_info["name"]
                    # Filter to only expected types
                    if type_name in EXPECTED_TYPES:
                        types_list.append({"name": type_name, "url": type_info["url"]})

                # Sort alphabetically
                types_list.sort(key=lambda x: x["name"])
                print(f"✅ Encontrados {len(types_list)} tipos válidos")
                return types_list
            else:
                print(f"❌ Error obteniendo tipos: {response.status_code}")
                return []
        except Exception as e:
            print(f"❌ Error: {e}")
            return []

    def get_pokemon_for_type(self, type_name, type_url):
        """Get all Pokemon for a specific type"""
        print(f"\n🔎 Obteniendo Pokémon del tipo '{type_name}'...")

        try:
            response = requests.get(type_url)
            if response.status_code == 200:
                data = response.json()
                pokemon_list = []

                for pokemon_entry in data["pokemon"]:
                    pokemon_info = pokemon_entry["pokemon"]
                    pokemon_list.append(
                        {"name": pokemon_info["name"], "url": pokemon_info["url"]}
                    )

                print(
                    f"  📊 {len(pokemon_list)} Pokémon encontrados para tipo '{type_name}'"
                )
                return pokemon_list
            else:
                print(
                    f"❌ Error obteniendo Pokémon para tipo {type_name}: {response.status_code}"
                )
                return []
        except Exception as e:
            print(f"❌ Error: {e}")
            return []

    def get_pokemon_height(self, pokemon_name, pokemon_url):
        """Get height for a specific Pokemon"""
        # Check cache first
        if pokemon_name in self.pokemon_cache:
            return self.pokemon_cache[pokemon_name]

        try:
            response = requests.get(pokemon_url)
            if response.status_code == 200:
                data = response.json()
                height = data["height"]

                # Cache the result
                self.pokemon_cache[pokemon_name] = height
                return height
            else:
                print(
                    f"❌ Error obteniendo altura para {pokemon_name}: {response.status_code}"
                )
                return None
        except Exception as e:
            print(f"❌ Error obteniendo altura para {pokemon_name}: {e}")
            return None

    def calculate_type_averages(self):
        """Calculate average height for each Pokemon type"""
        print("\n🧮 INICIANDO CÁLCULO DE ALTURAS PROMEDIO")
        print("=" * 60)

        # Get all types
        types_list = self.get_all_types()
        if not types_list:
            print("❌ No se pudieron obtener los tipos")
            return None

        results = {}

        for type_info in types_list:
            type_name = type_info["name"]
            type_url = type_info["url"]

            print(f"\n🎯 Procesando tipo: {type_name.upper()}")
            print("-" * 40)

            # Get all Pokemon for this type
            pokemon_list = self.get_pokemon_for_type(type_name, type_url)

            if not pokemon_list:
                print(f"⚠️ No se encontraron Pokémon para el tipo {type_name}")
                results[type_name] = 0.000
                continue

            # Get heights for all Pokemon of this type
            heights = []
            processed_count = 0

            for pokemon in pokemon_list:
                pokemon_name = pokemon["name"]
                pokemon_url = pokemon["url"]

                height = self.get_pokemon_height(pokemon_name, pokemon_url)
                if height is not None:
                    heights.append(height)
                    processed_count += 1

                    # Progress indicator every 10 Pokemon
                    if processed_count % 10 == 0:
                        print(
                            f"    Procesados: {processed_count}/{len(pokemon_list)} Pokémon..."
                        )

                # Be nice to the API
                time.sleep(0.1)

            # Calculate average
            if heights:
                average_height = sum(heights) / len(heights)
                results[type_name] = round(average_height, 3)
                print(f"  📏 Promedio calculado: {results[type_name]}")
                print(f"  📊 Pokémon procesados: {len(heights)}")
            else:
                results[type_name] = 0.000
                print(f"  ⚠️ Sin datos de altura válidos")

            print(f"  ✅ Tipo {type_name} completado")

        return results

    def submit_solution(self, heights_data):
        """Submit the calculated heights to the solution endpoint"""
        try:
            payload = {"heights": heights_data}
            response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

            print(f"\n📡 ENVIANDO SOLUCIÓN A CIUDAD PRISMA")
            print("=" * 50)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")

            if response.status_code == 200:
                print("🎉 ¡INFILTRACIÓN EXITOSA!")
                print("🏰 Las puertas de Ciudad Prisma se abren...")
                return True
            else:
                print("❌ La infiltración ha fallado")
                return False

        except Exception as e:
            print(f"❌ Error enviando solución: {e}")
            return False

    def run_infiltration(self):
        """Execute the complete Ciudad Prisma infiltration"""
        print("🌟 LA INFILTRACIÓN EN CIUDAD PRISMA")
        print("🔮 Año 3036 - Desafío de los Maestros de Datos")
        print(f"⏰ Tiempo de inicio: {datetime.now()}")
        print("=" * 60)
        print("🎯 Misión: Calcular altura promedio por tipo de Pokémon")
        print("📏 Precisión requerida: 3 decimales")
        print("🔤 Orden: Alfabético")
        print("=" * 60)

        # Calculate averages for all types
        heights_data = self.calculate_type_averages()

        if not heights_data:
            print("❌ Error calculando promedios")
            return False

        # Display results
        print("\n📊 RESULTADOS FINALES:")
        print("=" * 40)
        for type_name in sorted(heights_data.keys()):
            print(f"{type_name:>10}: {heights_data[type_name]:>8.3f}")

        # Save results
        result = {
            "timestamp": datetime.now().isoformat(),
            "challenge": "Ciudad Prisma - Infiltración de Datos",
            "heights": heights_data,
            "total_types": len(heights_data),
            "pokemon_cache_size": len(self.pokemon_cache),
        }

        with open("e6.json", "w") as f:
            json.dump(result, f, indent=2)

        print("📁 Resultados guardados en e6.json")

        # Submit solution
        success = self.submit_solution(heights_data)

        if success:
            print("\n🏆 MISIÓN COMPLETADA")
            print("🎊 Los guardianes de Ciudad Prisma han aceptado tu demostración")
            print("🗝️ El acceso a los secretos ancestrales ha sido concedido")
            print("✨ ¡La infiltración fue un éxito total!")
        else:
            print("\n💥 MISIÓN FALLIDA")
            print("🚫 Los guardianes rechazaron el intento de infiltración")

        return success


def main():
    """Main function"""
    infiltrator = CiudadPrismaInfiltration()
    infiltrator.run_infiltration()


if __name__ == "__main__":
    main()
