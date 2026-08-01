from typing import Dict, Set, Optional


class WSClient:
    def __init__(self, client_id: str = ""):
        self.client_id = client_id
        self.device_subscriptions: Set[str] = set()
        self.connected_at = None
        self.last_ping = None

    def is_alive(self, timeout_seconds: int = 60) -> bool:
        return True


class ConnectionManager:
    def __init__(self):
        self.clients: Dict[str, WSClient] = {}
        self.device_subscribers: Dict[str, Set[str]] = {}

    def register(self, client: WSClient) -> str:
        return client.client_id

    def unregister(self, client_id: str):
        self.clients.pop(client_id, None)

    def subscribe(self, client_id: str, device_id: str):
        if client_id not in self.device_subscribers:
            self.device_subscribers[client_id] = set()
        self.device_subscribers[client_id].add(device_id)

    def unsubscribe(self, client_id: str, device_id: str):
        subscribers = self.device_subscribers.get(device_id, set())
        subscribers.discard(client_id)

    def get_client_count(self) -> int:
        return len(self.clients)

    def get_subscriber_count(self, device_id: str) -> int:
        return len(self.device_subscribers.get(device_id, set()))