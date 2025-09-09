import json
import os
import hashlib

USERS_FILE = "users.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register(username, password):
    users = load_users()
    if username in users:
        return False, "Username already exists!"
    users[username] = {
        "password": hash_password(password),
        "score": 0
    }
    save_users(users)
    return True, "Registration successful!"

def login(username, password):
    users = load_users()
    if username not in users:
        return False, "User not found!"
    if users[username]["password"] != hash_password(password):
        return False, "Incorrect password!"
    return True, "Login successful!"
