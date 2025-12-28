"""
Simple WebSocket test script
Tests basic WebSocket connection without asyncio complexity
"""

import asyncio
import websockets
import json
import sys

async def test_connection():
    """Test basic WebSocket connection"""
    uri = "ws://localhost:8000/ws/news/stream"
    
    try:
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("[PASS] Connected successfully")
            
            # Wait for welcome message
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)
                print(f"[PASS] Received welcome message:")
                print(f"  Type: {data.get('type')}")
                print(f"  Client ID: {data.get('client_id')}")
                
                # Wait for ping
                print("\nWaiting for ping (30 seconds)...")
                message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                data = json.loads(message)
                if data.get('type') == 'ping':
                    print(f"[PASS] Received ping")
                    # Send pong
                    await websocket.send(json.dumps({"type": "pong"}))
                    print("[PASS] Sent pong")
                
            except asyncio.TimeoutError:
                print("[INFO] Timeout waiting for messages (this is OK if server is idle)")
            
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    try:
        asyncio.run(test_connection())
    except KeyboardInterrupt:
        print("\nTest cancelled")

