from datetime import datetime
from typing import List, Dict, Optional
from guardianx.theme import green, yellow, red, bright, dim, cyan, bold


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
        print(f"  {cyan('[EMAIL]')} To: {recipient} | Subject: {subject}")
        return True


class SMSChannel(NotificationChannel):
    def __init__(self, provider: str = ""):
        super().__init__("sms", enabled=bool(provider))
        self.provider = provider

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        print(f"  {cyan('[SMS]')} To: {recipient} | {body[:50]}...")
        return True


class PushChannel(NotificationChannel):
    def __init__(self, fcm_key: str = ""):
        super().__init__("push", enabled=bool(fcm_key))
        self.fcm_key = fcm_key

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        print(f"  {cyan('[PUSH]')} To: {recipient} | {subject}")
        return True


class WebhookChannel(NotificationChannel):
    def __init__(self, url: str = ""):
        super().__init__("webhook", enabled=bool(url))
        self.url = url

    def send(self, recipient: str, subject: str, body: str) -> bool:
        if not self.enabled:
            return False
        print(f"  {cyan('[WEBHOOK]')} URL: {self.url[:40]}... | Event: {subject}")
        return True


class NotificationGateway:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.channels: Dict[str, NotificationChannel] = {}
        self.notification_history: List[dict] = []
        self._register_default_channels()

    def _register_default_channels(self):
        self.register_channel(EmailChannel())
        self.register_channel(SMSChannel())
        self.register_channel(PushChannel())
        self.register_channel(WebhookChannel())

    def register_channel(self, channel: NotificationChannel):
        self.channels[channel.name] = channel

    def enable_channel(self, name: str):
        channel = self.channels.get(name)
        if channel:
            channel.enabled = True

    def disable_channel(self, name: str):
        channel = self.channels.get(name)
        if channel:
            channel.enabled = False

    def send_notification(
        self,
        recipient: str,
        subject: str,
        body: str,
        channels: List[str] = None,
    ) -> Dict:
        results = {}
        target_channels = channels or list(self.channels.keys())

        for ch_name in target_channels:
            channel = self.channels.get(ch_name)
            if channel and channel.enabled:
                try:
                    success = channel.send(recipient, subject, body)
                    results[ch_name] = "sent" if success else "failed"
                except Exception as e:
                    results[ch_name] = f"error: {str(e)}"
            elif channel:
                results[ch_name] = "disabled"
            else:
                results[ch_name] = "not_found"

        record = {
            "timestamp": datetime.now().isoformat(),
            "recipient": recipient,
            "subject": subject,
            "results": results,
        }
        self.notification_history.append(record)

        return results

    def send_device_alert(
        self,
        device_id: str,
        alert_level: str,
        message: str,
    ):
        recipients = self._get_device_recipients(device_id)
        subject = f"[GuardianX] {alert_level}: Device {device_id}"

        for recipient in recipients:
            self.send_notification(
                recipient,
                subject,
                message,
            )

    def _get_device_recipients(self, device_id: str) -> List[str]:
        return [f"owner-{device_id[:8]}@guardianx.io"]

    def get_notification_history(
        self, limit: int = 50
    ) -> List[dict]:
        return self.notification_history[-limit:]

    def render_notification_log(self, limit: int = 10):
        history = self.notification_history[-limit:]
        print(section("Notification Log"))
        print()
        if not history:
            print(dim("  No notifications sent yet."))
            return

        headers = ["Time", "Recipient", "Subject", "Channels"]
        rows = []
        for n in history:
            channels_str = ", ".join(
                f"{k}:{v}" for k, v in n.get("results", {}).items()
            )
            rows.append([
                n["timestamp"][:19],
                n["recipient"][:20],
                n["subject"][:30],
                channels_str[:25],
            ])
        print(table(headers, rows, [10, 22, 32, 28]))
        print()