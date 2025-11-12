#!/usr/bin/env python3
"""Simple iMessage monitor that prints new inbound messages and auto-replies."""

from __future__ import annotations

import asyncio
import signal
from datetime import datetime
from typing import Optional

from imessage_monitor.monitor import iMessageMonitor
from imessage_monitor.outbound import OutboundMessageSender
from imessage_monitor.exceptions import OutboundMessageError
from imessage_monitor.utils import apple_timestamp_to_datetime


def extract_message_text(message: dict) -> str:
    """Return a user-friendly text representation of a message payload."""
    text_fields = (
        "message_text",
        "decoded_attributed_body",
    )
    for field in text_fields:
        value = message.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def extract_sender_identifier(message: dict) -> Optional[str]:
    """Return the best available identifier for the inbound sender."""
    for field in ("handle_id_str", "uncanonicalized_id", "chat_identifier"):
        value = message.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def format_apple_timestamp(timestamp: Optional[int]) -> str:
    """Convert an Apple nanosecond timestamp into an ISO-formatted string."""
    if isinstance(timestamp, (int, float)) and timestamp > 0:
        try:
            return apple_timestamp_to_datetime(int(timestamp)).strftime("%Y-%m-%d %H:%M:%S")
        except (ValueError, OverflowError):
            pass
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


async def main() -> None:
    """Entry point for the monitoring loop."""
    monitor = iMessageMonitor()
    outbound = OutboundMessageSender(monitor.config)

    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()

    # Gracefully handle Ctrl+C / kill
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            # Signal handlers can fail on some platforms (e.g., Windows)
            pass

    async def send_auto_reply(recipient: str) -> None:
        """Send the automatic acknowledgement message."""
        reply_text = f"Read by bot at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        try:
            await outbound.send_message(recipient, reply_text)
            print(f"↪️  Auto-replied to {recipient}")
        except OutboundMessageError as exc:
            print(f"⚠️  Failed to send auto-reply to {recipient}: {exc}")
        except Exception as exc:  # pragma: no cover - defensive
            print(f"⚠️  Unexpected error sending auto-reply to {recipient}: {exc}")

    def handle_incoming_message(message: dict) -> None:
        """Callback invoked for each new message."""
        if message.get("is_from_me"):
            return  # Ignore messages we sent ourselves

        sender = extract_sender_identifier(message)
        body = extract_message_text(message)
        received_at = format_apple_timestamp(message.get("date"))

        print(f"📩 {received_at} | {sender or 'Unknown sender'}: {body or '[no text]'}")

        if not sender:
            print("⚠️  Skipping auto-reply because sender could not be resolved.")
            return

        if not outbound.validate_recipient(sender):
            print(f"⚠️  Skipping auto-reply; unsupported recipient format: {sender}")
            return

        loop.create_task(send_auto_reply(sender))

    monitor.start(message_callback=handle_incoming_message)
    print("✅ iMessage monitor started. Waiting for new messages… (Ctrl+C to stop)")

    try:
        await stop_event.wait()
    finally:
        monitor.stop()
        print("🛑 iMessage monitor stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except FileNotFoundError as exc:
        print(f"❌ Cannot start monitor: {exc}")
    except KeyboardInterrupt:
        pass

