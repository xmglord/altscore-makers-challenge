#!/usr/bin/env python3

import requests
import json
import time
import base64
from datetime import datetime, timedelta

# API Configuration
DOOR_URL = "https://makers-challenge.altscore.ai/v1/s1/e8/actions/door"
SOLUTION_URL = "https://makers-challenge.altscore.ai/v1/s1/e8/solution"
API_KEY = "<your-api-key>"

HEADERS = {"API-KEY": API_KEY, "Content-Type": "application/json"}


class AltwartsMagicDoorQuest:
    def __init__(self):
        self.door_responses = []
        self.collected_messages = []
        self.collected_keys = []

    def wait_for_exact_second(self, target_second):
        """Wait for exact second within current or next minute with epsilon delay"""
        current_time = datetime.now()

        # Calculate target time with small epsilon (100ms) to avoid exact boundary
        epsilon = 0.1  # 100ms delay within the second
        target_time = current_time.replace(
            second=target_second, microsecond=int(epsilon * 1000000)
        )

        # If target second has passed, wait for next minute
        if target_time <= current_time:
            target_time += timedelta(minutes=1)

        wait_time = (target_time - current_time).total_seconds()

        if wait_time > 0.05:  # Only wait if more than 50ms
            print(
                f"⏰ Esperando {wait_time:.3f}s hasta segundo {target_second}.{int(epsilon*1000)}ms..."
            )
            time.sleep(wait_time)

        return datetime.now()

    def open_door_at_second(
        self, door_number, target_second, key=None, use_first_second_timing=False
    ):
        """Open door at specific second timing"""
        print(f"\n🚪 PUERTA #{door_number}")
        if key:
            print(f"🔑 Llave: '{key}'")
        if use_first_second_timing:
            print(f"⏰ Esperando primer segundo (timing crítico)")
        print("=" * 50)

        # Wait for exact timing
        if use_first_second_timing:
            execution_time = self.wait_for_exact_second(0)  # First second for door 1
        else:
            # For other doors, wait for their specific second
            execution_time = self.wait_for_exact_second(target_second)

        # Different strategies for different doors
        if door_number == 1:
            payload = {}  # Empty payload works for first door
            request_headers = HEADERS
        else:
            # Try sending key as custom header instead of cookie
            payload = {}  # Keep payload empty
            request_headers = HEADERS.copy()
            if key:
                request_headers["gryffindor"] = key

        print(f"📤 ENVIANDO REQUEST:")
        print(f"   URL: {DOOR_URL}")
        print(f"   Headers: {request_headers}")
        print(f"   Payload: {payload}")

        try:
            response = requests.post(DOOR_URL, headers=request_headers, json=payload)

            print(f"\n📥 RESPUESTA RECIBIDA:")
            print(f"🎯 Ejecutado en: {execution_time.strftime('%H:%M:%S.%f')[:-3]}")
            print(f"📊 Status: {response.status_code}")
            print(f"⏱️ Response Time: {response.elapsed.total_seconds():.3f}s")
            print(f"⏰ Segundo real: {execution_time.second}")
            print(f"🌐 URL final: {response.url}")

            # Show raw response
            print(f"\n📄 RAW RESPONSE:")
            print(f"   Status Code: {response.status_code}")
            print(f"   Reason: {response.reason}")
            print(f"   Content: {response.text}")

            # Analyze response
            analysis = self.analyze_door_response(response, door_number, target_second)

            # Store door data
            door_data = {
                "door_number": door_number,
                "target_second": target_second,
                "actual_second": execution_time.second,
                "key_used": key,
                "status_code": response.status_code,
                "response": response.text,
                "headers": dict(response.headers),
                "analysis": analysis,
                "timestamp": execution_time.isoformat(),
            }

            self.door_responses.append(door_data)
            return response, analysis

        except Exception as e:
            print(f"❌ Error opening door {door_number}: {e}")
            return None, None

    def analyze_door_response(self, response, door_number, target_second):
        """Analyze door response for messages and clues"""
        analysis = {
            "decoded_cookies": [],
            "response_message": None,
            "base64_values": [],
            "success": response.status_code == 200,
        }

        print(f"\n🔍 ANÁLISIS PUERTA #{door_number} (Segundo {target_second})")
        print("-" * 40)

        # Analyze ALL headers
        print("📋 TODOS LOS HEADERS:")
        for header_name, header_value in response.headers.items():
            print(f"   📄 {header_name}: {header_value}")
            if "cookie" in header_name.lower():
                print(f"      🍪 (Cookie detected)")

                # Extract and decode cookie values
                if '"' in header_value:
                    parts = header_value.split('"')
                    for part in parts:
                        if "=" in part and len(part) > 4:
                            try:
                                decoded = base64.b64decode(part).decode("utf-8")
                                print(f"      🔓 {part} → {decoded}")
                                analysis["decoded_cookies"].append(decoded)
                                analysis["base64_values"].append(decoded)
                                if decoded not in self.collected_keys:
                                    self.collected_keys.append(decoded)
                            except:
                                pass

        # Analyze response body
        try:
            if response.text:
                json_data = response.json()
                print(f"📄 Response Body: {json_data}")

                for key, value in json_data.items():
                    if isinstance(value, str):
                        analysis["response_message"] = value
                        if value not in self.collected_messages:
                            self.collected_messages.append(value)

                        # Check for Base64 in response
                        words = value.split()
                        for word in words:
                            if "=" in word and len(word) > 4:
                                try:
                                    decoded = base64.b64decode(word).decode("utf-8")
                                    print(
                                        f"      🔓 Response Base64: {word} → {decoded}"
                                    )
                                    analysis["base64_values"].append(decoded)
                                    if decoded not in self.collected_keys:
                                        self.collected_keys.append(decoded)
                                except:
                                    pass
        except:
            print(f"📄 Raw Response: {response.text}")
            analysis["response_message"] = response.text

        return analysis

    def test_door_2_approach(self, key, target_second, approach_type, skip_wait=False):
        """Test specific approach for door 2"""
        use_first_second = target_second == 0

        if approach_type == "header":
            # Send key in header
            payload = {}
            request_headers = HEADERS.copy()
            request_headers["gryffindor"] = key
            print(f"   📤 Enviando: Header gryffindor={key}, segundo {target_second}")
        else:  # payload
            # Send key in payload
            payload = {"gryffindor": key}
            request_headers = HEADERS
            print(f"   📤 Enviando: Payload gryffindor={key}, segundo {target_second}")

        # Wait for exact timing (unless skip_wait is True)
        if not skip_wait:
            if use_first_second:
                execution_time = self.wait_for_exact_second(0)
            else:
                execution_time = self.wait_for_exact_second(target_second)

        try:
            response = requests.post(DOOR_URL, headers=request_headers, json=payload)
            print(f"   📥 Status: {response.status_code} - {response.text}")

            # Simplified analysis for consecutive tests
            analysis = {
                "status_code": response.status_code,
                "response_text": response.text,
            }
            return response, analysis

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return None, None

    def traverse_door_sequence(self):
        """Traverse doors using correct strategy"""

        current_key = None

        # Door 1: First second timing, empty payload
        print(f"\n🎯 === PUERTA 1 === (Primera puerta - timing crítico)")
        response1, analysis1 = self.open_door_at_second(
            1, 0, None, use_first_second_timing=True
        )

        if response1 and response1.status_code == 200:
            print(f"✅ Primera puerta abierta!")
            # Extract key from cookie for next door
            if analysis1["decoded_cookies"]:
                current_key = analysis1["decoded_cookies"][0]  # Should be "Altwarts"
                print(f"🔑 Llave para siguiente puerta: '{current_key}'")
        else:
            print(f"❌ Primera puerta falló")
            return self.construct_final_message()

        # Door 2: Test correct sequence within same minute
        if current_key:
            print(f"\n🎯 === SECUENCIA CORRECTA PUERTA 1 + 2 ===")

            # Test 1: Door 1 at second 0, Door 2 with HEADER at second 1
            print(f"\n🧪 Test 1: Puerta 1 (segundo 0) → Puerta 2 HEADER (segundo 1)")
            self.wait_for_exact_second(0)

            # Door 1 at second 0
            response_1 = requests.post(DOOR_URL, headers=HEADERS, json={})
            print(f"   📥 Puerta 1: Status {response_1.status_code}")

            # Door 2 with header at second 1 (within same minute)
            response2a, analysis2a = self.test_door_2_approach(
                current_key, 1, "header", skip_wait=False
            )

            # Test 2: Door 1 at second 0, Door 2 with PAYLOAD at second 1
            print(f"\n🧪 Test 2: Puerta 1 (segundo 0) → Puerta 2 PAYLOAD (segundo 1)")
            self.wait_for_exact_second(0)

            # Door 1 at second 0
            response_1b = requests.post(DOOR_URL, headers=HEADERS, json={})
            print(f"   📥 Puerta 1: Status {response_1b.status_code}")

            # Door 2 with payload at second 1 (within same minute)
            response2b, analysis2b = self.test_door_2_approach(
                current_key, 1, "payload", skip_wait=False
            )

        return self.construct_final_message()

    def construct_final_message(self):
        """Construct final message from collected data"""
        # Try different combinations for final message
        potential_messages = []

        # 1. Concatenate all unique keys
        if self.collected_keys:
            unique_keys = list(dict.fromkeys(self.collected_keys))  # Remove duplicates
            concatenated_keys = "".join(unique_keys)
            potential_messages.append(concatenated_keys)

        # 2. Join keys with spaces
        if self.collected_keys:
            unique_keys = list(dict.fromkeys(self.collected_keys))
            spaced_keys = " ".join(unique_keys)
            potential_messages.append(spaced_keys)

        # 3. First letters of each successful door message
        successful_doors = [d for d in self.door_responses if d["status_code"] == 200]
        if successful_doors:
            first_letters = ""
            for door in successful_doors:
                if door["analysis"]["response_message"]:
                    msg = door["analysis"]["response_message"]
                    # Extract first letter of meaningful words
                    words = msg.replace("¡", "").replace("!", "").split()
                    for word in words:
                        if len(word) > 3 and word.isalpha():
                            first_letters += word[0].upper()
                            break
            if first_letters:
                potential_messages.append(first_letters)

        # 4. Try "Revelio" pattern - the spell itself might be the answer
        revelio_variations = ["Revelio", "REVELIO", "revelio"]
        potential_messages.extend(revelio_variations)

        return potential_messages

    def submit_solution(self, message):
        """Submit final message solution"""
        payload = {"hidden_message": message}

        try:
            print(f"\n📡 ENVIANDO SOLUCIÓN: '{message}'")
            print("=" * 40)
            print(f"📤 REQUEST DETAILS:")
            print(f"   URL: {SOLUTION_URL}")
            print(f"   Headers: {HEADERS}")
            print(f"   Payload: {payload}")

            response = requests.post(SOLUTION_URL, headers=HEADERS, json=payload)

            print(f"\n📥 SOLUTION RESPONSE:")
            print(f"   Status: {response.status_code}")
            print(f"   Reason: {response.reason}")
            print(f"   Content: {response.text}")
            print(f"   Headers: {dict(response.headers)}")

            # Parse response
            try:
                response_data = response.json()
                print(f"   Parsed JSON: {response_data}")

                # Check for success indicators
                if response_data.get("result") == "correct":
                    return True, response.text
                elif response_data.get("result") == "incorrect":
                    return False, response.text
                else:
                    return False, response.text
            except:
                print(f"   Non-JSON response")
                return False, response.text

        except Exception as e:
            print(f"❌ Error: {e}")
            return False, str(e)

    def run_complete_quest(self):
        """Execute complete Altwarts magic door quest"""
        print("🧙‍♂️ EL HECHIZO DE LA PUERTA MÁGICA - QUEST COMPLETA")
        print(f"⏰ Inicio: {datetime.now()}")
        print("=" * 60)

        # Run the door sequence
        potential_messages = self.traverse_door_sequence()  # Use new strategy

        return False


def main():
    """Main function"""
    wizard = AltwartsMagicDoorQuest()
    wizard.run_complete_quest()


if __name__ == "__main__":
    main()
