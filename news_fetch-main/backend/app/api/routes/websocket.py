"""
WebSocket Routes
Real-time news updates via WebSocket

Phase 3.6: WebSocket/SSE Implementation
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
import json
from app.utils.logger import get_logger
from app.services.websocket_manager import connection_manager

router = APIRouter()
logger = get_logger("websocket")


@router.websocket("/news/stream")
async def news_stream(websocket: WebSocket):
    """
    WebSocket endpoint for real-time news updates and alerts.
    
    Establishes a persistent WebSocket connection for receiving real-time updates
    about new articles, breaking news, and statistics changes.
    
    **Query Parameters:**
    - `client_id`: Optional client identifier for reconnection support (e.g., `?client_id=abc123`)
    
    **Connection:**
    - Connect to: `ws://localhost:8000/ws/news/stream`
    - Connection remains open until client disconnects
    - Server sends ping every 30 seconds to keep connection alive
    
    **Events Sent to Client:**
    
    1. **connection** - Welcome message on connect
    ```json
    {
      "type": "connection",
      "timestamp": "2025-12-26T12:00:00",
      "client_id": "uuid-here",
      "message": "Connected to news stream"
    }
    ```
    
    2. **new_article** - New article processed
    ```json
    {
      "type": "new_article",
      "timestamp": "2025-12-26T12:00:00",
      "data": {
        "id": "...",
        "title": "...",
        "source": "...",
        "credibility_score": 85
      }
    }
    ```
    
    3. **breaking_news** - Breaking news alert
    ```json
    {
      "type": "breaking_news",
      "timestamp": "2025-12-26T12:00:00",
      "priority": "critical",
      "data": {
        "id": "...",
        "title": "...",
        "source": "..."
      }
    }
    ```
    
    4. **stats_update** - Statistics update
    ```json
    {
      "type": "stats_update",
      "timestamp": "2025-12-26T12:00:00",
      "data": {
        "message": "Statistics updated"
      }
    }
    ```
    
    5. **ping** - Keep-alive ping (every 30 seconds)
    ```json
    {
      "type": "ping",
      "timestamp": "2025-12-26T12:00:00"
    }
    ```
    
    **Client Messages:**
    
    - **pong** - Response to ping
    ```json
    {
      "type": "pong"
    }
    ```
    
    - **subscribe** - Subscribe to specific events (optional)
    ```json
    {
      "type": "subscribe",
      "events": ["new_article", "breaking_news"]
    }
    ```
    
    **Features:**
    - Automatic reconnection support (use same `client_id` in query params)
    - Message queuing for missed messages (up to 100 messages)
    - Connection health monitoring
    - Multiple client support
    - Ping/pong keep-alive mechanism
    
    **Example JavaScript Client:**
    ```javascript
    const ws = new WebSocket('ws://localhost:8000/ws/news/stream?client_id=my-client-123');
    
    ws.onopen = () => console.log('Connected');
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'ping') {
            ws.send(JSON.stringify({ type: 'pong' }));
        }
    };
    ```
    """
    # Get client_id from query parameters if provided
    client_id = None
    if websocket.query_params:
        client_id = websocket.query_params.get("client_id")
    
    # Connect client
    client_id = await connection_manager.connect(websocket, client_id)
    
    try:
        # Send welcome message
        welcome_message = {
            "type": "connection",
            "timestamp": connection_manager.connection_metadata[client_id]["connected_at"].isoformat(),
            "client_id": client_id,
            "message": "Connected to news stream"
        }
        await connection_manager.send_personal_message(welcome_message, client_id)
        
        # Send any queued messages (for reconnection)
        await connection_manager.send_queued_messages(client_id)
        
        # Start ping task
        ping_task = asyncio.create_task(_ping_client(client_id))
        
        try:
            # Main message loop
            while True:
                # Wait for client message (with timeout for ping)
                try:
                    # Receive message from client (non-blocking with timeout)
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                    
                    try:
                        message = json.loads(data)
                        message_type = message.get("type")
                        
                        if message_type == "pong":
                            # Client responded to ping
                            logger.debug(f"Received pong from client {client_id}")
                        elif message_type == "subscribe":
                            # Client wants to subscribe to specific events
                            events = message.get("events", [])
                            logger.info(f"Client {client_id} subscribed to events: {events}")
                            # Store subscription preferences (can be extended)
                        else:
                            logger.debug(f"Received message from client {client_id}: {message_type}")
                    except json.JSONDecodeError:
                        logger.warning(f"Invalid JSON from client {client_id}: {data}")
                    
                except asyncio.TimeoutError:
                    # Timeout - send ping to check connection
                    await connection_manager.send_personal_message({
                        "type": "ping",
                        "timestamp": connection_manager.connection_metadata[client_id]["last_activity"].isoformat()
                    }, client_id)
                    continue
                
        finally:
            # Cancel ping task
            ping_task.cancel()
            try:
                await ping_task
            except asyncio.CancelledError:
                pass
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected: {client_id}")
    except Exception as e:
        logger.error(f"Error in WebSocket connection {client_id}: {e}", exc_info=True)
    finally:
        await connection_manager.disconnect(client_id)


async def _ping_client(client_id: str):
    """
    Send periodic ping to client to keep connection alive
    
    Args:
        client_id: Client identifier
    """
    try:
        while True:
            await asyncio.sleep(30)  # Ping every 30 seconds
            
            if client_id in connection_manager.active_connections:
                await connection_manager.send_personal_message({
                    "type": "ping",
                    "timestamp": connection_manager.connection_metadata[client_id]["last_activity"].isoformat()
                }, client_id)
    except asyncio.CancelledError:
        pass
    except Exception as e:
        logger.error(f"Error in ping task for client {client_id}: {e}")


@router.get(
    "/news/stream/info",
    summary="Get WebSocket Connection Info",
    description="""
    Get information about active WebSocket connections.
    
    Returns metadata about all active WebSocket connections including:
    - Total number of connections
    - Connection details (client IDs, connection times, message counts)
    - Queued messages per connection
    
    **Example Request:**
    ```
    GET /ws/news/stream/info
    ```
    
    **Example Response:**
    ```json
    {
      "total_connections": 3,
      "connections": {
        "client-123": {
          "connected_at": "2025-12-26T12:00:00",
          "last_activity": "2025-12-26T12:05:00",
          "message_count": 15,
          "queued_messages": 0
        }
      }
    }
    ```
    """,
    responses={
        200: {
            "description": "Successfully retrieved connection information",
            "content": {
                "application/json": {
                    "example": {
                        "total_connections": 3,
                        "connections": {
                            "client-123": {
                                "connected_at": "2025-12-26T12:00:00",
                                "last_activity": "2025-12-26T12:05:00",
                                "message_count": 15,
                                "queued_messages": 0
                            }
                        }
                    }
                }
            }
        }
    }
)
async def get_stream_info():
    return connection_manager.get_connection_info()

