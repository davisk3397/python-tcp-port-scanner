"""
TCP Socket Server
Listens for client connections, receives messages, and sends responses.
"""

import socket
import sys

HOST = "127.0.0.1"
PORT = 12345
BUFFER_SIZE = 1024


def create_server(host: str = HOST, port: int = PORT) -> socket.socket:
    """Create, bind, and listen on a TCP server socket."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Windows allows multiple binds on the same port with SO_REUSEADDR,
    # which can hide server logs in a second terminal. Use exclusive bind.
    if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
    else:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(5)
    return server_socket


def handle_client(client_socket: socket.socket, client_address: tuple) -> None:
    """Receive messages from a connected client and send responses."""
    print(f"[+] Connection from {client_address[0]}:{client_address[1]}", flush=True)

    try:
        while True:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                print(f"[-] Client {client_address} disconnected.", flush=True)
                break

            message = data.decode("utf-8").strip()
            print(f"[<] Received from client: {message}", flush=True)

            response = f"Server received: {message}"
            client_socket.sendall(response.encode("utf-8"))
            print(f"[>] Sent to client: {response}", flush=True)

    except ConnectionResetError:
        print(f"[!] Client {client_address} reset the connection.", flush=True)
    finally:
        client_socket.close()
        print(f"[*] Connection with {client_address} closed.", flush=True)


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

    server_socket = None
    try:
        server_socket = create_server(host, port)
        print(f"[*] Server listening on {host}:{port}", flush=True)
        print("[*] Press Ctrl+C to shut down the server.", flush=True)

        # Short timeout lets Ctrl+C work on Windows while waiting for clients.
        server_socket.settimeout(1.0)
        while True:
            try:
                client_socket, client_address = server_socket.accept()
            except socket.timeout:
                continue
            handle_client(client_socket, client_address)

    except KeyboardInterrupt:
        print("\n[*] Server shutdown requested.")
    except OSError as error:
        print(f"Error: Could not start server on {host}:{port} - {error}")
        sys.exit(1)
    finally:
        if server_socket:
            server_socket.close()
            print("[*] Server socket closed.")


if __name__ == "__main__":
    main()
