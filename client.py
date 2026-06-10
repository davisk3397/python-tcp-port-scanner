"""
TCP Socket Client
Connects to a server, exchanges messages, and disconnects gracefully.
"""

import socket
import sys

HOST = "127.0.0.1"
PORT = 12345
BUFFER_SIZE = 1024


def connect_to_server(host: str = HOST, port: int = PORT) -> socket.socket:
    """Create a TCP socket and connect to the server."""
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))
    return client_socket


def send_message(client_socket: socket.socket, message: str) -> str:
    """Send a message to the server and return the server's response."""
    client_socket.sendall(message.encode("utf-8"))
    response = client_socket.recv(BUFFER_SIZE)
    return response.decode("utf-8")


def main() -> None:
    host = HOST
    port = PORT

    if len(sys.argv) >= 2:
        host = sys.argv[1]
    if len(sys.argv) >= 3:
        try:
            port = int(sys.argv[2])
        except ValueError:
            print(f"Error: Invalid port number '{sys.argv[2]}'.")
            sys.exit(1)

    client_socket = None
    try:
        print(f"[*] Connecting to {host}:{port}...")
        client_socket = connect_to_server(host, port)
        print(f"[+] Connected to server at {host}:{port}")
        print("[*] Type messages to send (type 'quit' to disconnect):")

        while True:
            message = input("> ").strip()
            if not message:
                continue
            if message.lower() == "quit":
                print("[*] Disconnecting from server...")
                break

            response = send_message(client_socket, message)
            print(f"[<] Server response: {response}")

    except ConnectionRefusedError:
        print(f"Error: Could not connect to {host}:{port}.")
        print("       The server may not be running.")
        sys.exit(1)
    except socket.gaierror:
        print(f"Error: Could not resolve host '{host}'.")
        sys.exit(1)
    except OSError as error:
        print(f"Error: Connection failed - {error}")
        sys.exit(1)
    finally:
        if client_socket:
            client_socket.close()
            print("[*] Client socket closed.")


if __name__ == "__main__":
    main()
