import json
import websocket

WS_URL = "ws://127.0.0.1:8000/ws/emails"

print("Connecting to:", WS_URL)

try:
    ws = websocket.create_connection(WS_URL, timeout=10)

    print("✅ Connected to WebSocket.")
    print("Waiting for message...")

    message = ws.recv()

    print("✅ Received WebSocket message:")
    print(json.dumps(json.loads(message), indent=2))

    ws.close()

except Exception as e:
    print("❌ WebSocket test failed.")
    print("Error:", str(e))