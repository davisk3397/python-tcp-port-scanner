"""
TCP Port Scanner
Scans authorized targets only: localhost (127.0.0.1) and scanme.nmap.org.
"""

import argparse
import socket
import sys
import time
from typing import List, Tuple

AUTHORIZED_HOSTS = {"127.0.0.1", "localhost", "scanme.nmap.org"}
DEFAULT_TIMEOUT = 1.0
DEFAULT_DELAY = 0.1


def validate_port(port: int) -> None:
    """Raise ValueError if port is outside the valid TCP range."""
    if port < 1 or port > 65535:
        raise ValueError(f"Port {port} is invalid. Use a value between 1 and 65535.")


def parse_port_list(port_string: str) -> List[int]:
    """Parse comma-separated ports or inclusive ranges like 20-25."""
    ports: List[int] = []

    for part in port_string.split(","):
        part = part.strip()
        if not part:
            continue

        if "-" in part:
            start_text, end_text = part.split("-", 1)
            try:
                start_port = int(start_text.strip())
                end_port = int(end_text.strip())
            except ValueError as error:
                raise ValueError(f"Invalid port range '{part}'.") from error

            if start_port > end_port:
                raise ValueError(f"Invalid port range '{part}': start must be <= end.")

            for port in range(start_port, end_port + 1):
                validate_port(port)
                ports.append(port)
        else:
            try:
                port = int(part)
            except ValueError as error:
                raise ValueError(f"Invalid port '{part}'.") from error
            validate_port(port)
            ports.append(port)

    if not ports:
        raise ValueError("No valid ports were provided.")

    return sorted(set(ports))


def is_authorized_host(host: str) -> bool:
    """Return True if the host is allowed for this assignment."""
    return host.lower() in AUTHORIZED_HOSTS


def resolve_host(host: str) -> str:
    """Resolve hostname to an IP address."""
    try:
        return socket.gethostbyname(host)
    except socket.gaierror as error:
        raise OSError(f"Could not resolve host '{host}'. Host may be unreachable.") from error


def scan_port(host: str, port: int, timeout: float) -> Tuple[int, bool]:
    """Attempt a TCP connection to a single port."""
    scanner_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    scanner_socket.settimeout(timeout)

    try:
        result = scanner_socket.connect_ex((host, port))
        return port, result == 0
    finally:
        scanner_socket.close()


def scan_ports(host: str, ports: List[int], timeout: float, delay: float) -> List[Tuple[int, bool]]:
    """Scan a list of ports and return (port, is_open) results."""
    resolved_host = resolve_host(host)
    print(f"[*] Scanning {host} ({resolved_host})")
    print(f"[*] Ports: {len(ports)} | Timeout: {timeout}s | Delay: {delay}s\n")

    results: List[Tuple[int, bool]] = []
    start_time = time.time()

    for index, port in enumerate(ports, start=1):
        port_number, is_open = scan_port(resolved_host, port, timeout)
        status = "OPEN" if is_open else "closed"
        print(f"[{index}/{len(ports)}] Port {port_number:5d} - {status}")
        results.append((port_number, is_open))

        if index < len(ports) and delay > 0:
            time.sleep(delay)

    elapsed = time.time() - start_time
    open_ports = [port for port, is_open in results if is_open]

    print("\n[*] Scan complete")
    print(f"[*] Duration: {elapsed:.2f} seconds")
    print(f"[*] Open ports: {open_ports if open_ports else 'None'}")

    return results


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Ethical TCP port scanner for authorized hosts only."
    )
    parser.add_argument(
        "host",
        help="Target host (127.0.0.1, localhost, or scanme.nmap.org)",
    )
    parser.add_argument(
        "-p",
        "--ports",
        required=True,
        help="Ports to scan (examples: 22,80,443 or 20-25 or 1-100)",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"Connection timeout in seconds (default: {DEFAULT_TIMEOUT})",
    )
    parser.add_argument(
        "-d",
        "--delay",
        type=float,
        default=DEFAULT_DELAY,
        help=f"Delay between scan attempts in seconds (default: {DEFAULT_DELAY})",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    host = args.host.strip()

    if not is_authorized_host(host):
        print("Error: Unauthorized target host.")
        print("       Allowed targets: 127.0.0.1, localhost, scanme.nmap.org")
        sys.exit(1)

    try:
        ports = parse_port_list(args.ports)
    except ValueError as error:
        print(f"Error: {error}")
        sys.exit(1)

    if args.timeout <= 0:
        print("Error: Timeout must be greater than 0.")
        sys.exit(1)

    if args.delay < 0:
        print("Error: Delay cannot be negative.")
        sys.exit(1)

    try:
        scan_ports(host, ports, args.timeout, args.delay)
    except OSError as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
