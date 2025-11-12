# iMessage Auto-Responder

This project uses [`imessage-monitor`](https://libraries.io/pypi/imessage-monitor) to watch the macOS Messages database and automatically acknowledge inbound texts with a “Read by bot at …” reply.

## Prerequisites

- macOS with the built-in Messages app configured for iMessage.
- Python 3.9+ (the repo currently uses the system `python3`—3.13 on this machine).
- Full Disk Access granted to the terminal or IDE running the code so it can read `~/Library/Messages/chat.db`.
- Optional but sometimes required: temporarily disable System Integrity Protection (SIP) if macOS blocks database reads. Understand the security implications before doing so.

## Setup

```bash
cd /Users/huzi/Documents/projects/TC/automation
python3 -m venv env
source env/bin/activate
pip install imessage-monitor
```

The virtual environment (`env/`) is already checked into this workspace, but you can recreate it any time using the commands above.

## Run the monitor

```bash
source env/bin/activate
python main.py
```

While running:
- New inbound messages are printed with a timestamp and sender identifier.
- Each message gets an automatic reply: `Read by bot at YYYY-MM-DD HH:MM:SS`.
- Press `Ctrl+C` to stop the monitor cleanly.

## Troubleshooting

- Ensure the Messages app stays open and signed in; AppleScript cannot send replies otherwise.
- If no messages appear, confirm Full Disk Access is enabled for your shell / IDE.
- For reply failures, check the terminal output for AppleScript errors or invalid recipient formats.


