from datetime import datetime
from typing import List, Dict


class NotificationChannel:
    def __init__(self, name: str, enabled: bool = True):
        self.name = name
        self.enabled = enabled

    def send(self, recipient: str, subject: str, body: str) -> bool:
        raise NotImplementedError


class EmailChannel(NotificationChannel):
    def __init__(self, smtp_server: str = "", smtp_port: int = 587):
        super().__init__("email", enabled=bool(smtp_server))
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        return True


class SMSChannel(NotificationChannel):
    def __init__(self, provider: str = ""):
        super().__init__("sms", enabled=bool(provider))
        self.provider = provider

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        return True


class PushChannel(NotificationChannel):
    def __init__(self, fcm_key: str = ""):
        super().__init__("push", enabled=bool(fcm_key))
        self.fcm_key = fcm_key

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        return True


class WebhookChannel(NotificationChannel):
    def __init__(self, url: str = ""):
        super().__init__("webhook", enabled=bool(url))
        self.url = url

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        return True