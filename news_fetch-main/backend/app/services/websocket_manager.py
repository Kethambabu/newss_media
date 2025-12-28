"""
WebSocket Connection Manager
Manages multiple WebSocket connections and broadcasts messages
"""

from typing import Dict, List, Set
from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
from datetime import datetime, timezone
from collections import deque
from app.utils.logger import get_logger

logger = get_logger("websocket_manager")


class ConnectionManager:
    """
    Manages WebSocket connections and message broadcasting
    
    Features:
    - Multiple client connection management
    - Message queuing for disconnected clients
    - Broadcast to all or specific clients
    - Connection health monitoring
    """
    
    def __init__(self, max_queue_size: int = 100):
        """
        Initialize connection manager
        
        Args:
            max_queue_size: Maximum number of queued messages per connection
        """
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_queues: Dict[str, deque] = {}
        self.connection_metadata: Dict[str, dict] = {}
        self.max_queue_size = max_queue_size
        self._lock = asyncio.Lock()
    
    async def connect(self, websocket: WebSocket, client_id: str = None) -> str:
        """
        Accept a new WebSocket connection
        
        Args:
            websocket: WebSocket connection
            client_id: Optional client identifier (generated if not provided)
        
        Returns:
            Client ID
        """
        if client_id is None:
            import uuid
            client_id = str(uuid.uuid4())
        
        await websocket.accept()
        
        async with self._lock:
            self.active_connections[client_id] = websocket
            self.connection_queues[client_id] = deque(maxlen=self.max_queue_size)
            self.connection_metadata[client_id] = {
                "connected_at": datetime.now(timezone.utc),
                "last_activity": datetime.now(timezone.utc),
                "message_count": 0
            }
        
        logger.info(f"WebSocket client connected: {client_id}")
        return client_id
    
    async def disconnect(self, client_id: str):
        """
        Disconnect a WebSocket client
        
        Args:
            client_id: Client identifier
        """
        async with self._lock:
            if client_id in self.active_connections:
                del self.active_connections[client_id]
            if client_id in self.connection_queues:
                del self.connection_queues[client_id]
            if client_id in self.connection_metadata:
                del self.connection_metadata[client_id]
        
        logger.info(f"WebSocket client disconnected: {client_id}")
    
    async def send_personal_message(self, message: dict, client_id: str):
        """
        Send a message to a specific client
        
        Args:
            message: Message dictionary to send
            client_id: Client identifier
        """
        if client_id not in self.active_connections:
            logger.warning(f"Attempted to send message to disconnected client: {client_id}")
            return
        
        websocket = self.active_connections[client_id]
        
        try:
            message_json = json.dumps(message)
            await websocket.send_text(message_json)
            
            # Update metadata
            if client_id in self.connection_metadata:
                self.connection_metadata[client_id]["last_activity"] = datetime.now(timezone.utc)
                self.connection_metadata[client_id]["message_count"] += 1
            
            logger.debug(f"Sent message to client {client_id}: {message.get('type', 'unknown')}")
        except Exception as e:
            logger.error(f"Error sending message to client {client_id}: {e}")
            # Remove connection on error
            await self.disconnect(client_id)
    
    async def broadcast(self, message: dict, exclude_clients: Set[str] = None):
        """
        Broadcast a message to all connected clients
        
        Args:
            message: Message dictionary to broadcast
            exclude_clients: Set of client IDs to exclude from broadcast
        """
        if exclude_clients is None:
            exclude_clients = set()
        
        disconnected = []
        
        async with self._lock:
            client_ids = list(self.active_connections.keys())
        
        for client_id in client_ids:
            if client_id not in exclude_clients:
                try:
                    await self.send_personal_message(message, client_id)
                except Exception as e:
                    logger.error(f"Error broadcasting to client {client_id}: {e}")
                    disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            await self.disconnect(client_id)
        
        logger.info(f"Broadcasted message to {len(client_ids) - len(exclude_clients)} clients: {message.get('type', 'unknown')}")
    
    async def queue_message(self, message: dict, client_id: str):
        """
        Queue a message for a client (for reconnection)
        
        Args:
            message: Message dictionary to queue
            client_id: Client identifier
        """
        if client_id in self.connection_queues:
            self.connection_queues[client_id].append({
                "message": message,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            logger.debug(f"Queued message for client {client_id}: {message.get('type', 'unknown')}")
    
    async def send_queued_messages(self, client_id: str):
        """
        Send all queued messages to a client (on reconnection)
        
        Args:
            client_id: Client identifier
        """
        if client_id not in self.connection_queues:
            return
        
        queue = self.connection_queues[client_id]
        sent_count = 0
        
        while queue:
            try:
                queued_item = queue.popleft()
                await self.send_personal_message(queued_item["message"], client_id)
                sent_count += 1
            except Exception as e:
                logger.error(f"Error sending queued message to client {client_id}: {e}")
                break
        
        if sent_count > 0:
            logger.info(f"Sent {sent_count} queued messages to client {client_id}")
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_connection_info(self) -> dict:
        """Get information about all connections"""
        return {
            "total_connections": len(self.active_connections),
            "connections": {
                client_id: {
                    "connected_at": metadata["connected_at"].isoformat(),
                    "last_activity": metadata["last_activity"].isoformat(),
                    "message_count": metadata["message_count"],
                    "queued_messages": len(self.connection_queues.get(client_id, deque()))
                }
                for client_id, metadata in self.connection_metadata.items()
            }
        }


# Global connection manager instance
connection_manager = ConnectionManager()


async def broadcast_new_article(article_data: dict):
    """
    Broadcast a new article to all connected clients
    
    Args:
        article_data: Article data dictionary
    """
    message = {
        "type": "new_article",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": article_data
    }
    await connection_manager.broadcast(message)
    logger.info(f"Broadcasted new article: {article_data.get('title', 'Unknown')[:50]}")


async def broadcast_breaking_news(article_data: dict, priority: str = "medium"):
    """
    Broadcast a breaking news alert to all connected clients
    
    Args:
        article_data: Article data dictionary
        priority: Priority level (critical, high, medium)
    """
    message = {
        "type": "breaking_news",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "priority": priority,
        "data": article_data
    }
    await connection_manager.broadcast(message)
    logger.info(f"Broadcasted breaking news alert: {article_data.get('title', 'Unknown')[:50]}")


async def broadcast_stats_update(stats_data: dict):
    """
    Broadcast statistics update to all connected clients
    
    Args:
        stats_data: Statistics data dictionary
    """
    message = {
        "type": "stats_update",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": stats_data
    }
    await connection_manager.broadcast(message)
    logger.info("Broadcasted statistics update")


async def broadcast_trends_update(trends_data: dict):
    """
    Broadcast trends update to all connected clients
    
    Args:
        trends_data: Trends data dictionary with trending topics
    """
    message = {
        "type": "trends_update",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": trends_data
    }
    await connection_manager.broadcast(message)
    logger.info(f"Broadcasted trends update: {len(trends_data.get('trends', []))} trending topics")

