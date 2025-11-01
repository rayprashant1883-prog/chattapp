import socket
import threading
import json
import os
from datetime import datetime

HOST = "0.0.0.0"  # Local IP
PORT = 5000

USERS_FILE = "users.json"
CHAT_FILE = "chat_history.txt"

clients = []

# Load users
if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r") as f:
        users = json.load(f)
else:
    users = {}

def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

def save_message(msg):
    with open(CHAT_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def load_history():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, "r", encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f.readlines()]
    return []

def handle_client(conn, addr):
    try:
        # Login / register
        data = conn.recv(1024).decode()
        username, password = data.split(":", 1)
        if username in users:
            if users[username] != password:
                conn.send("LOGIN_FAILED".encode())
                conn.close()
                return
        else:
            users[username] = password
            save_users()
        conn.send("LOGIN_SUCCESS".encode())
        clients.append(conn)

        # Send chat history
        history = load_history()
        for msg in history:
            conn.send(msg.encode() + b"\n")

        # Listen for messages
        while True:
            msg = conn.recv(1024)
            if not msg:
                break
            message = msg.decode()
            full_msg = f"{username}: {message}"
            save_message(full_msg)
            for c in clients:
                if c != conn:
                    c.send(full_msg.encode())
    except:
        pass
    finally:
        if conn in clients:
            clients.remove(conn)
        conn.close()

# Start server
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(50)
print(f"Local Server running on {HOST}:{PORT}")

while True:
    conn, addr = server.accept()
    threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
