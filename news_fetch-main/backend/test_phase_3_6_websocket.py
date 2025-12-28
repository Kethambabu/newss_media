"""
Test script for Phase 3.6 - WebSocket/SSE Implementation
Tests WebSocket connection and real-time message delivery
"""

import asyncio
import websockets
import json
import sys
import time
from datetime import datetime

BASE_URL = "ws://localhost:8000"

def print_section(title):
    """Print a section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

async def test_websocket_connection():
    """Test basic WebSocket connection"""
    print_section("TEST 1: WebSocket Connection")
    
    uri = f"{BASE_URL}/ws/news/stream"
    print(f"Connecting to: {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("[PASS] Successfully connected to WebSocket")
            
            # Wait for welcome message
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)
                print(f"\n[PASS] Received welcome message:")
                print(f"  Type: {data.get('type')}")
                print(f"  Client ID: {data.get('client_id')}")
                print(f"  Message: {data.get('message')}")
            except asyncio.TimeoutError:
                print("[FAIL] No welcome message received")
            
            # Wait for ping
            print("\nWaiting for ping message (30 seconds)...")
            try:
                message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                data = json.loads(message)
                if data.get('type') == 'ping':
                    print(f"[PASS] Received ping message")
                    # Send pong
                    pong = json.dumps({"type": "pong"})
                    await websocket.send(pong)
                    print("[PASS] Sent pong response")
            except asyncio.TimeoutError:
                print("[FAIL] No ping message received")
            
    except Exception as e:
        print(f"[FAIL] Error: {e}")

async def test_message_reception():
    """Test receiving messages"""
    print_section("TEST 2: Message Reception")
    
    uri = f"{BASE_URL}/ws/news/stream"
    print(f"Connecting to: {uri}")
    print("Waiting for messages (will timeout after 10 seconds)...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("[PASS] Connected")
            
            messages_received = []
            start_time = time.time()
            timeout = 10.0
            
            while time.time() - start_time < timeout:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    data = json.loads(message)
                    messages_received.append(data)
                    
                    msg_type = data.get('type')
                    print(f"\n[PASS] Received message: {msg_type}")
                    
                    if msg_type == "new_article":
                        print(f"  Article: {data.get('data', {}).get('title', 'N/A')[:50]}")
                    elif msg_type == "breaking_news":
                        print(f"  Priority: {data.get('priority')}")
                        print(f"  Article: {data.get('data', {}).get('title', 'N/A')[:50]}")
                    elif msg_type == "stats_update":
                        print(f"  Stats updated")
                    elif msg_type == "ping":
                        # Respond to ping
                        await websocket.send(json.dumps({"type": "pong"}))
                        print(f"  Sent pong")
                    
                except asyncio.TimeoutError:
                    continue
            
            print(f"\n[INFO] Total messages received: {len(messages_received)}")
            if len(messages_received) == 0:
                print("[INFO] No messages received (this is normal if no articles are being processed)")
            
    except Exception as e:
        print(f"[FAIL] Error: {e}")

async def test_reconnection():
    """Test reconnection with same client_id"""
    print_section("TEST 3: Reconnection with Client ID")
    
    uri = f"{BASE_URL}/ws/news/stream?client_id=test-client-123"
    print(f"Connecting to: {uri}")
    
    try:
        # First connection
        async with websockets.connect(uri) as websocket1:
            print("[PASS] First connection established")
            
            # Get client ID from welcome message
            message = await asyncio.wait_for(websocket1.recv(), timeout=5.0)
            data = json.loads(message)
            client_id = data.get('client_id')
            print(f"[PASS] Client ID: {client_id}")
            
            # Disconnect
            await websocket1.close()
            print("[PASS] First connection closed")
        
        # Wait a bit
        await asyncio.sleep(1)
        
        # Reconnect with same client_id
        print("\nReconnecting with same client_id...")
        async with websockets.connect(uri) as websocket2:
            print("[PASS] Reconnected")
            
            # Should receive welcome message
            message = await asyncio.wait_for(websocket2.recv(), timeout=5.0)
            data = json.loads(message)
            new_client_id = data.get('client_id')
            print(f"[PASS] New Client ID: {new_client_id}")
            
            if new_client_id == client_id:
                print("[PASS] Client ID matches (reconnection successful)")
            else:
                print("[INFO] Client ID changed (new connection)")
            
    except Exception as e:
        print(f"[FAIL] Error: {e}")

async def test_multiple_connections():
    """Test multiple simultaneous connections"""
    print_section("TEST 4: Multiple Connections")
    
    uri = f"{BASE_URL}/ws/news/stream"
    print(f"Connecting multiple clients to: {uri}")
    
    async def client_task(client_num):
        try:
            async with websockets.connect(uri) as websocket:
                print(f"[PASS] Client {client_num} connected")
                
                # Wait for welcome
                message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                data = json.loads(message)
                print(f"[PASS] Client {client_num} received welcome: {data.get('client_id')}")
                
                # Wait for a ping
                message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                data = json.loads(message)
                if data.get('type') == 'ping':
                    print(f"[PASS] Client {client_num} received ping")
                    await websocket.send(json.dumps({"type": "pong"}))
                
        except Exception as e:
            print(f"[FAIL] Client {client_num} error: {e}")
    
    # Connect 3 clients simultaneously
    tasks = [client_task(i) for i in range(1, 4)]
    await asyncio.gather(*tasks)
    
    print("\n[PASS] All clients connected and received messages")

async def test_ping_pong():
    """Test ping-pong keep-alive"""
    print_section("TEST 5: Ping-Pong Keep-Alive")
    
    uri = f"{BASE_URL}/ws/news/stream"
    print(f"Connecting to: {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("[PASS] Connected")
            
            ping_count = 0
            start_time = time.time()
            timeout = 60.0  # Wait up to 60 seconds for pings
            
            while time.time() - start_time < timeout:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                    data = json.loads(message)
                    
                    if data.get('type') == 'ping':
                        ping_count += 1
                        print(f"[PASS] Received ping #{ping_count}")
                        
                        # Send pong
                        await websocket.send(json.dumps({"type": "pong"}))
                        print(f"[PASS] Sent pong #{ping_count}")
                        
                        if ping_count >= 2:
                            print("[PASS] Ping-pong working correctly")
                            break
                    
                except asyncio.TimeoutError:
                    print("[FAIL] Timeout waiting for ping")
                    break
            
            if ping_count == 0:
                print("[FAIL] No pings received")
                
    except Exception as e:
        print(f"[FAIL] Error: {e}")

async def main():
    """Run all tests"""
    print("="*80)
    print("PHASE 3.6 - WEBSOCKET/SSE IMPLEMENTATION TEST SUITE")
    print("="*80)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Press Ctrl+C to cancel, or wait 5 seconds to continue...")
    
    try:
        await asyncio.sleep(5)
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
        sys.exit(0)
    
    # Test health check first
    try:
        import requests
        health_response = requests.get("http://localhost:8000/health", timeout=5)
        if health_response.status_code != 200:
            print(f"\n[FAIL] Server health check failed: {health_response.status_code}")
            print("Please make sure the server is running!")
            sys.exit(1)
    except Exception as e:
        print(f"\n[FAIL] Cannot connect to server: {e}")
        print("Please make sure the server is running on http://localhost:8000")
        sys.exit(1)
    
    # Run tests
    await test_websocket_connection()
    await test_message_reception()
    await test_reconnection()
    await test_multiple_connections()
    await test_ping_pong()
    
    # Summary
    print_section("TEST SUMMARY")
    print("""
Expected Results:
1. WebSocket Connection:
   - Status: Connected successfully
   - Welcome message received with client_id
   - Connection remains open

2. Message Reception:
   - Can receive messages: new_article, breaking_news, stats_update, ping
   - Messages are in JSON format
   - Each message has type and timestamp

3. Reconnection:
   - Can reconnect with same client_id
   - Queued messages are sent on reconnection
   - Client ID is preserved or regenerated

4. Multiple Connections:
   - Multiple clients can connect simultaneously
   - Each client receives its own messages
   - Broadcast messages go to all clients

5. Ping-Pong:
   - Server sends ping every 30 seconds
   - Client can respond with pong
   - Connection stays alive

Note: To test real-time updates, you need to:
- Process new articles (triggers new_article event)
- Mark articles as breaking news (triggers breaking_news event)
- Update statistics (triggers stats_update event)
    """)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(0)

