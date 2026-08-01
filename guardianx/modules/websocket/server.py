import json
import asyncio
from datetime import datetime
from typing import Dict, Set, Optional, Callable
from guardianx.theme import green, cyan, yellow, red, bright, dim


class WSClient:
    def __init__(self, websocket, user_id: str = "anonymous"):
        self.websocket = websocket
        self.user_id = user_id
        self.device_subscriptions: Set[str] = set()
        self.connected_at = datetime.now()
        self.last_ping = datetime.now()

    async def send(self, data: dict):
        try:
            await self.websocket.send_json(data)
            self.last_ping = datetime.now()
        except Exception:
            pass

    async def send_event(self, event_type: str, payload: dict):
        message = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": payload,
        }
        await self.send(message)

    def is_subscribed(self, device_id: str) -> bool:
        return device_id in self.device_subscriptions

    def subscribe(self, device_id: str):
        self.device_subscriptions.add(device_id)

    def unsubscribe(self, device_id: str):
        self.device_subscriptions.discard(device_id)

    def is_alive(self, timeout_seconds: int = 60) -> bool:
        delta = (datetime.now() - self.last_ping).total_seconds()
        return delta < timeout_seconds


class ConnectionManager:
    def __init__(self):
        self.clients: Dict[str, WSClient] = {}
        self.device_subscribers: Dict[str, Set[str]] = {}

    def register(self, client: WSClient) -> str:
        client_id = f"ws-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        self.clients[client_id] = client
        return client_id

    def unregister(self, client_id: str):
        client = self.clients.pop(client_id, None)
        if client:
            for device_id in client.device_subscriptions:
                subscribers = self.device_subscribers.get(device_id, set())
                subscribers.discard(client_id)
                if not subscribers:
                    self.device_subscribers.pop(device_id, None)

    def subscribe(self, client_id: str, device_id: str):
        client = self.clients.get(client_id)
        if client:
            client.subscribe(device_id)
            if device_id not in self.device_subscribers:
                self.device_subscribers[device_id] = set()
            self.device_subscribers[device_id].add(client_id)

    def unsubscribe(self, client_id: str, device_id: str):
        client = self.clients.get(client_id)
        if client:
            client.unsubscribe(device_id)
            subscribers = self.device_subscribers.get(device_id, set())
            subscribers.discard(client_id)
            if not subscribers:
                self.device_subscribers.pop(device_id, None)

    async def broadcast_to_device(self, device_id: str, event_type: str, payload: dict):
        subscribers = self.device_subscribers.get(device_id, set())
        dead_clients = []
        for client_id in subscribers:
            client = self.clients.get(client_id)
            if client and client.is_alive():
                await client.send_event(event_type, payload)
            else:
                dead_clients.append(client_id)
        for cid in dead_clients:
            self.unregister(cid)

    async def broadcast_to_all(self, event_type: str, payload: dict):
        dead_clients = []
        for client_id, client in self.clients.items():
            if client.is_alive():
                await client.send_event(event_type, payload)
            else:
                dead_clients.append(client_id)
        for cid in dead_clients:
            self.unregister(cid)

    def get_client_count(self) -> int:
        return len(self.clients)

    def get_subscriber_count(self, device_id: str) -> int:
        return len(self.device_subscribers.get(device_id, set()))


class WebSocketServer:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.manager = ConnectionManager()
        self.running = False
        self.port = self.config.get("websocket_port", 8444)
        self.handlers: Dict[str, Callable] = {}

    def register_handler(self, event_type: str, handler: Callable):
        self.handlers[event_type] = handler

    async def handle_client(self, websocket, path: str):
        client = WSClient(websocket)
        client_id = self.manager.register(client)
        print(f"{green('[WS]')} Client connected: {client_id}")

        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await self._process_message(client_id, data)
                except json.JSONDecodeError:
                    await client.send({"type": "error", "message": "Invalid JSON"})
        except Exception:
            pass
        finally:
            self.manager.unregister(client_id)
            print(f"{red('[WS]')} Client disconnected: {client_id}")

    async def _process_message(self, client_id: str, data: dict):
        msg_type = data.get("type", "")
        payload = data.get("data", {})

        if msg_type == "subscribe":
            device_id = payload.get("device_id", "")
            self.manager.subscribe(client_id, device_id)
            await self.manager.clients[client_id].send({
                "type": "subscribed",
                "device_id": device_id,
            })

        elif msg_type == "unsubscribe":
            device_id = payload.get("device_id", "")
            self.manager.unsubscribe(client_id, device_id)

        elif msg_type == "ping":
            await self.manager.clients[client_id].send({"type": "pong"})

        elif msg_type == "command":
            command = payload.get("command", "")
            device_id = payload.get("device_id", "")
            await self._handle_command(client_id, command, device_id, payload)

        elif msg_type in self.handlers:
            await self.handlers[msg_type](client_id, payload)

    async def _handle_command(self, client_id: str, command: str, device_id: str, payload: dict):
        client = self.manager.clients.get(client_id)
        if not client:
            return

        if command == "lock":
            await client.send_event("command_result", {
                "command": "lock",
                "device_id": device_id,
                "status": "executed",
            })
        elif command == "unlock":
            await client.send_event("command_result", {
                "command": "unlock",
                "device_id": device_id,
                "status": "executed",
            })
        elif command == "locate":
            await client.send_event("command_result", {
                "command": "locate",
                "device_id": device_id,
                "location": payload.get("location", "Unknown"),
            })
        elif command == "status":
            await client.send_event("command_result", {
                "command": "status",
                "device_id": device_id,
                "status": "online",
            })

    async def start(self):
        try:
            import websockets
            self.running = True
            server = await websockets.serve(
                self.handle_client,
                "0.0.0.0",
                self.port,
            )
            print(f"{green('[WS]')} WebSocket server started on port {self.port}")
            await server.wait_closed()
        except ImportError:
            print(yellow("[WS] websockets library not installed, skipping"))
        except Exception as e:
            print(red(f"[WS] Error: {e}"))

    def stop(self):
        self.running = False