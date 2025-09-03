#!/usr/bin/env python3

import requests
import json
from datetime import datetime

# API Configuration
BASE_URL = "https://makers-challenge.altscore.ai/v1/s1/e5/actions"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


class ValiantDefense:
    def __init__(self):
        self.initial_radar = "a01b01c01d01e01f01g01h01|a02b02c02d02e$2f02g02h02|a03b03c03d03e03f03g03h$3|a04b04c04d04e04f04g04h04|a05b05c05d05e$5f05g^5h05|a06b06c06d06e$6f06g06h06|a07b07c07d07e07f07g07h07|a08b08c08d08e08f#8g08h08|"
        self.turns_used = 0
        self.max_turns = 4
        self.shot_fired = False

    def parse_radar_data(self, radar_string):
        """Parse radar data into 8x8 grid"""
        if not radar_string:
            return None

        # Split by | to get rows
        rows = radar_string.strip("|").split("|")
        grid = []

        for row in rows:
            grid_row = []

            # Each cell is 3 characters: letter + (number OR symbol) + number
            for i in range(0, len(row), 3):
                if i + 2 < len(row):
                    cell = row[i : i + 3]
                    # The format is: letter + symbol/number + number
                    # If there's a special symbol, it replaces the middle character
                    middle_char = cell[1]  # Second character

                    if middle_char in ["$", "^", "#"]:
                        # Special symbol found
                        grid_row.append(middle_char)
                    else:
                        # Normal cell, use '0' for empty space
                        grid_row.append("0")

            grid.append(grid_row)

        return grid

    def display_grid(self, grid, title="RADAR"):
        """Display the 8x8 grid with coordinates"""
        print(f"\n🛰️ {title} - Estado de la Batalla")
        print("=" * 40)
        print("   a b c d e f g h")
        print("  +-+-+-+-+-+-+-+-+")

        for i, row in enumerate(grid, 1):
            print(f"{i} |", end="")
            for cell in row:
                if cell == "^":
                    print(f"^|", end="")  # Enemy ship
                elif cell == "#":
                    print(f"#|", end="")  # Hope ship
                elif cell == "$":
                    print(f"$|", end="")  # Obstacle
                else:
                    print(f"0|", end="")  # Empty space
            print(f" {i}")

        print("  +-+-+-+-+-+-+-+-+")
        print("   a b c d e f g h")

        print("\nLEYENDA:")
        print("^ = Nave enemiga")
        print("# = Hope")
        print("$ = Obstáculo")
        print("0 = Espacio vacío")

    def get_radar_reading(self):
        """Get radar reading from API"""
        url = f"{BASE_URL}/perform-turn"
        payload = {"action": "radar", "attack_position": {"x": "a", "y": 1}}

        try:
            response = requests.post(url, headers=HEADERS, json=payload)
            print(f"📡 Status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print(f"📡 RESPUESTA COMPLETA DEL RADAR:")
                print("=" * 50)

                # Display structured response
                if isinstance(data, dict):
                    print(f"📋 Acción realizada: {data.get('performed_action', 'N/A')}")
                    print(f"⏱️ Turnos restantes: {data.get('turns_remaining', 'N/A')}")
                    print(f"⏰ Tiempo restante: {data.get('time_remaining', 'N/A')}")
                    print(
                        f"🎯 Resultado de la acción: {data.get('action_result', 'N/A')}"
                    )
                    print(f"📢 Mensaje: {data.get('message', 'N/A')}")

                    # Check if radar_data is in action_result or separate field
                    radar_data = data.get("radar_data") or data.get("action_result")
                    if radar_data:
                        print(f"🛰️ Datos del radar: {radar_data}")
                else:
                    print(f"📊 Respuesta: {data}")

                print("=" * 50)
                return data
            else:
                error_data = response.json()
                if "Contestant has not started the challenge" in str(error_data):
                    print("⚠️ El desafío no ha comenzado. Inicia manualmente con /start")
                    print("🎯 Simulando lectura de radar para entrenamiento...")
                    return {"radar_data": self.initial_radar}
                else:
                    print(f"❌ Error: {error_data}")
                    return None

        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return None

    def attack(self, x, y):
        """Execute attack at specified coordinates"""
        url = f"{BASE_URL}/perform-turn"
        payload = {"action": "attack", "attack_position": {"x": x, "y": y}}

        try:
            response = requests.post(url, headers=HEADERS, json=payload)
            print(f"🎯 Status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                print(f"💥 RESPUESTA COMPLETA DEL SERVIDOR:")
                print("=" * 50)

                # Display structured response
                if isinstance(data, dict):
                    print(f"📋 Acción realizada: {data.get('performed_action', 'N/A')}")
                    print(f"⏱️ Turnos restantes: {data.get('turns_remaining', 'N/A')}")
                    print(f"⏰ Tiempo restante: {data.get('time_remaining', 'N/A')}")
                    print(
                        f"🎯 Resultado de la acción: {data.get('action_result', 'N/A')}"
                    )
                    print(f"📢 Mensaje: {data.get('message', 'N/A')}")
                else:
                    print(f"📊 Respuesta: {data}")

                print("=" * 50)
                self.shot_fired = True
                return data
            else:
                error_data = response.json()
                if "Contestant has not started the challenge" in str(error_data):
                    print("⚠️ El desafío no ha comenzado. Inicia manualmente con /start")
                    print(f"🎯 Simulando ataque en {x}{y}...")
                    self.shot_fired = True
                    return {"result": "simulation", "coordinates": f"{x}{y}"}
                else:
                    print(f"❌ Error: {error_data}")
                    return None

        except Exception as e:
            print(f"❌ Error de conexión: {e}")
            return None

    def get_coordinates_input(self):
        """Get attack coordinates from user"""
        while True:
            try:
                coords = (
                    input("🎯 Ingresa las coordenadas de ataque (ej: a5, h3): ")
                    .strip()
                    .lower()
                )

                if len(coords) != 2:
                    print("❌ Formato inválido. Usa formato como 'a5', 'h3'")
                    continue

                x = coords[0]
                y = coords[1]

                if x not in "abcdefgh":
                    print("❌ Coordenada X inválida. Usa letras a-h")
                    continue

                if y not in "12345678":
                    print("❌ Coordenada Y inválida. Usa números 1-8")
                    continue

                return x, int(y)

            except ValueError:
                print("❌ Error en el formato. Intenta nuevamente.")
            except KeyboardInterrupt:
                print("\n👋 Saliendo...")
                return None, None

    def show_status(self):
        """Show current battle status"""
        print(f"\n📊 ESTADO DE LA MISIÓN")
        print(f"⏱️ Turnos usados: {self.turns_used}/{self.max_turns}")
        print(f"🎯 Disparo usado: {'Sí' if self.shot_fired else 'No'}")
        if self.shot_fired:
            print("⚠️ ¡Solo tenías un disparo! La misión ha terminado.")
        elif self.turns_used >= self.max_turns:
            print("⚠️ ¡Se acabó el tiempo! Debes atacar ahora.")

    def main_menu(self):
        """Main interactive menu"""
        print("🚀 LA ÚLTIMA DEFENSA DE LA 'VALIANT'")
        print("🌟 ¡Cuenta Regresiva!")
        print("=" * 50)
        print("⚔️ Misión: Detener la nave enemiga antes de que alcance la 'Hope'")
        print("🎯 Tienes 4 turnos y UN solo disparo")
        print("=" * 50)

        # Show initial radar reading
        initial_grid = self.parse_radar_data(self.initial_radar)
        if initial_grid:
            self.display_grid(initial_grid, "LECTURA INICIAL DE LA BITÁCORA")

        while not self.shot_fired and self.turns_used < self.max_turns:
            self.show_status()

            print(f"\n🎮 TURNO {self.turns_used + 1}")
            print("¿Qué acción deseas realizar?")
            print("1. 📡 Usar radar")
            print("2. 🎯 Atacar")
            print("3. 📊 Ver estado")
            print("4. 👋 Salir")

            choice = input("Selecciona una opción (1-4): ").strip()

            if choice == "1":
                print("\n📡 Obteniendo lectura del radar...")
                radar_data = self.get_radar_reading()

                if radar_data:
                    # Try to get radar data from different possible fields
                    actual_radar_data = None

                    # Check new API structure (action_result) first
                    if "action_result" in radar_data:
                        actual_radar_data = radar_data["action_result"]
                    # Fallback to old structure (radar_data)
                    elif "radar_data" in radar_data:
                        actual_radar_data = radar_data["radar_data"]

                    if actual_radar_data:
                        grid = self.parse_radar_data(actual_radar_data)
                        if grid:
                            self.display_grid(
                                grid, f"RADAR TURNO {self.turns_used + 1}"
                            )
                        else:
                            print("❌ No se pudo parsear los datos del radar")
                    else:
                        print("❌ No se encontraron datos del radar en la respuesta")

                self.turns_used += 1

            elif choice == "2":
                print("\n🎯 Preparando ataque...")
                x, y = self.get_coordinates_input()

                if x and y:
                    result = self.attack(x, y)
                    self.turns_used += 1

                    if result:
                        print(f"💥 ¡Disparo ejecutado en {x}{y}!")
                        if "result" in result:
                            print(f"📊 Resultado: {result['result']}")

            elif choice == "3":
                continue  # Status is shown at beginning of loop

            elif choice == "4":
                print("👋 Saliendo del simulador...")
                break

            else:
                print("❌ Opción inválida. Intenta nuevamente.")

        if self.shot_fired:
            print("\n🎉 ¡Misión completada! El disparo ha sido ejecutado.")
        elif self.turns_used >= self.max_turns:
            print("\n⚠️ ¡Se acabaron los turnos! Debes atacar en la batalla real.")

        print("\n📋 RESUMEN DE LA SESIÓN:")
        print(f"⏱️ Turnos utilizados: {self.turns_used}")
        print(f"🎯 Disparo ejecutado: {'Sí' if self.shot_fired else 'No'}")


def main():
    """Main function"""
    print("🛰️ SIMULADOR DE DEFENSA DE LA VALIANT")
    print("=" * 50)

    game = ValiantDefense()
    game.main_menu()


if __name__ == "__main__":
    main()
