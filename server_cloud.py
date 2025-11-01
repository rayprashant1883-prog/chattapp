# server_cloud.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import json, os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allows mobile app to connect

# Files to store users and chat history
USERS_FILE = "users.json"
CHAT_FILE = "chat_history.txt"

# Load users
if os.path.exists(USERS_FILE):
    with open(USERS_FILE, "r") as f:
        users = json.load(f)
else:
    users = {}

# Save users
def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)

# Save messages
def save_message(msg):
    with open(CHAT_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# Load messages
def load_history():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, "r", encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f.readlines()]
    return []

# Test endpoint
@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"status": "ok", "message": "Server is running"})

# Login/register
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    if not username or not password:
        return jsonify({"status": "fail", "reason": "missing credentials"}), 400

    if username in users:
        if users[username] == password:
            return jsonify({"status": "ok"})
        else:
            return jsonify({"status": "fail", "reason": "wrong password"}), 401
    else:
        users[username] = password
        save_users()
        return jsonify({"status": "ok"})

# Send a message
@app.route("/send", methods=["POST"])
def send():
    data = request.get_json(force=True)
    username = data.get("username", "").strip()
    msg = data.get("msg", "").strip()
    if not username or not msg:
        return jsonify({"status": "fail", "reason": "missing data"}), 400
    timestamp = datetime.utcnow().isoformat() + "Z"
    full_msg = f"[{timestamp}] {username}: {msg}"
    save_message(full_msg)
    return jsonify({"status": "ok", "message": full_msg})

# Get all messages
@app.route("/messages", methods=["GET"])
def messages():
    return jsonify({"messages": load_history()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
