# Python TCP Port Scanner - Midterm Project

Python socket client/server and ethical TCP port scanner for academic submission.

## Files

| File | Description |
|------|-------------|
| `server.py` | TCP server that listens, receives messages, and responds |
| `client.py` | TCP client that connects, sends messages, and disconnects |
| `port_scanner.py` | Port scanner for authorized hosts only |

## Requirements

- Python 3.x (Windows: use `py` launcher)
- Standard library only (`socket`, `argparse`, `sys`, `time`)

## Quick Start (Windows)

```powershell
cd C:\app
py server.py
```

In a second terminal:

```powershell
cd C:\app
py client.py
```

Port scanner examples:

```powershell
py port_scanner.py 127.0.0.1 -p 21,22,80,443
py port_scanner.py 127.0.0.1 -p 12340-12350
py port_scanner.py scanme.nmap.org -p 22,80,9929
```

## Authorized Scan Targets

- `127.0.0.1` / `localhost`
- `scanme.nmap.org`

Scanning any other host is blocked by the script.

## Screenshot Tip

Run this before each screenshot so the timestamp is visible:

```powershell
Get-Date -Format "yyyy-MM-dd HH:mm:ss"
```
